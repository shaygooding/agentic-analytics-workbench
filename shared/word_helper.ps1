<#
.SYNOPSIS
    Shared Word helper: open a .docx in a hidden Word, report its page count,
    optionally export a PDF, and close the Word it started.

.DESCRIPTION
    Every Word check in this repo goes through this script, so Word never
    stays running in the background holding a file open.

    Safety rules:
    - It records the process ID (PID) of the Word it starts, and keeps a
      handle to that process so Windows cannot reuse the PID meanwhile.
    - In `finally` it closes the document and calls a plain Quit().
    - If that process is still running afterward, it stops that process only.
    - It never touches any other Word process. If it cannot tell which
      process it started, it stops nothing, says so, and exits with code 2.

    Known limit: if Shay opens Word in the second between the "before"
    snapshot and Word starting here, and Windows hands this script her Word
    instead of a new one, it would look new. Unlikely; not tested.

    Written in PowerShell, not Python (CLAUDE.md §4): Word automation is
    Windows-only and PowerShell drives it with no extra packages.

.PARAMETER DocxPath
    The Word file to open (opened read-only).

.PARAMETER PdfPath
    Optional. If given, the document is exported to this PDF path.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File shared/word_helper.ps1 `
        -DocxPath report/report.docx -PdfPath report/report.pdf

.OUTPUTS
    Prints "Pages: N", "PDF: <path>" (if exported), and the cleanup result.
    Exit codes: 0 success; 1 the check or export failed; 2 cleanup could not
    confirm the Word it started is closed (check Task Manager). If both
    happen, the exit code is 2.
#>
param(
    [Parameter(Mandatory = $true)][string]$DocxPath,
    [string]$PdfPath
)

$ErrorActionPreference = 'Stop'

# Win32 calls used to find the PID behind Word's main window.
# Why: the Word COM object does not expose its own process ID.
Add-Type -Namespace WordHelper -Name Native -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern System.IntPtr FindWindow(string lpClassName, string lpWindowName);
[DllImport("user32.dll")]
public static extern uint GetWindowThreadProcessId(System.IntPtr hWnd, out uint lpdwProcessId);
'@

# Resolve paths to full paths now, because Word does not know our current folder.
$docxFull = (Resolve-Path -LiteralPath $DocxPath).Path
$pdfFull = $null
if ($PdfPath) {
    $pdfFull = [System.IO.Path]::GetFullPath(
        [System.IO.Path]::Combine((Get-Location).Path, $PdfPath))
}

# Record which Word processes exist before we start.
# Why: a PID that existed before this script is never ours, so it is never stopped.
$wordPidsBefore = @(Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
    ForEach-Object { $_.Id })

$word = $null
$docs = $null
$doc = $null
$ourPid = $null
$ourProc = $null
$checkFailed = $false
$wordStarted = $false
$cleanupFailed = $false

try {
    # Start a hidden Word with a unique window caption, then look up the
    # process that owns that window. Word's main window class is "OpusApp".
    $word = New-Object -ComObject Word.Application
    $wordStarted = $true
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $caption = "word-helper-" + [guid]::NewGuid().ToString()
    $word.Caption = $caption

    $hwnd = [WordHelper.Native]::FindWindow("OpusApp", $caption)
    if ($hwnd -ne [System.IntPtr]::Zero) {
        $foundPid = [uint32]0
        [void][WordHelper.Native]::GetWindowThreadProcessId($hwnd, [ref]$foundPid)
        $ourPid = [int]$foundPid
    }

    # If the window lookup failed, fall back to "exactly one new WINWORD
    # process since we started". Anything else is ambiguous, so we record no PID.
    if (-not $ourPid) {
        $newPids = @(Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
            Where-Object { $wordPidsBefore -notcontains $_.Id } |
            ForEach-Object { $_.Id })
        if ($newPids.Count -eq 1) { $ourPid = $newPids[0] }
    }

    # Never treat a Word that was already running as ours.
    if ($ourPid -and ($wordPidsBefore -contains $ourPid)) {
        Write-Output "Note: Word attached to an existing process ($ourPid); it will not be quit or stopped."
        $ourPid = $null
    }

    # Keep the Process object for our Word. Holding it keeps a handle open,
    # so Windows cannot give this PID to another process before cleanup.
    if ($ourPid) {
        $ourProc = Get-Process -Id $ourPid -ErrorAction SilentlyContinue
        # Reading .Handle makes the object open and keep a process handle;
        # without it, each later call reopens the process by PID number.
        if ($ourProc) {
            try { $null = $ourProc.Handle } catch { $ourProc = $null }
        }
        if (-not $ourProc -or $ourProc.ProcessName -ne 'WINWORD') {
            $ourPid = $null
            $ourProc = $null
        }
    }
    Write-Output ("Word PID started by this script: " + $(if ($ourPid) { $ourPid } else { "unknown" }))

    # Open the document read-only, without adding it to Word's recent files.
    # Arguments: FileName, ConfirmConversions, ReadOnly, AddToRecentFiles.
    # Hold the Documents collection in a variable so it can be released.
    $docs = $word.Documents
    $doc = $docs.Open($docxFull, $false, $true, $false)

    # Page count (2 = wdStatisticPages).
    $pages = $doc.ComputeStatistics(2)
    Write-Output "Pages: $pages"

    # Optional PDF export (17 = wdExportFormatPDF).
    if ($pdfFull) {
        $doc.ExportAsFixedFormat($pdfFull, 17)
        Write-Output "PDF: $pdfFull"
    }
}
catch {
    $checkFailed = $true
    Write-Output "ERROR: $($_.Exception.Message)"
}
finally {
    # Close the document without saving. Each step has its own try, so one
    # failure cannot skip the steps after it.
    if ($doc) {
        try { $doc.Saved = $true; $doc.Close() } catch { Write-Output "Close failed: $($_.Exception.Message)" }
        try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) } catch {}
    }
    if ($docs) {
        try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($docs) } catch {}
    }

    # Plain Quit() with no arguments (Quit(0) fails from PowerShell),
    # only if this Word is ours.
    if ($word) {
        if ($ourProc) {
            try { $word.Quit() } catch { Write-Output "Quit failed: $($_.Exception.Message)" }
        }
        try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) } catch {}
    }
    $doc = $null
    $docs = $null
    $word = $null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()

    if ($ourProc) {
        # Give Quit() up to 10 seconds to finish closing Word.
        # Tested 2026-12-03 on Shay's machine: after a document had been
        # opened, Word often did not exit after Quit(), though sometimes it
        # did; cause unknown. Once it had not exited after 90 s (observed
        # once in manual testing; not reproduced). So expect the
        # stop step below to run often, not rarely.
        try { [void]$ourProc.WaitForExit(10000) } catch { Write-Output "Wait failed: $($_.Exception.Message)" }

        if ($ourProc.HasExited) {
            Write-Output "Cleanup: Word $ourPid closed."
        }
        else {
            # Still running: stop this process only (the same Process object,
            # so it cannot be a different process), then confirm it is gone.
            try { $ourProc.Kill() } catch { Write-Output "Stop failed: $($_.Exception.Message)" }
            try { [void]$ourProc.WaitForExit(10000) } catch {}
            if ($ourProc.HasExited) {
                Write-Output "Cleanup: Word $ourPid did not exit after Quit(); stopped that process only."
            }
            else {
                $cleanupFailed = $true
                Write-Output "Cleanup FAILED: Word $ourPid is still running. End it in Task Manager."
            }
        }
    }
    elseif ($wordStarted) {
        # PID unknown: we may have left a hidden Word running, so report failure.
        $newPidsNow = @(Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
            Where-Object { $wordPidsBefore -notcontains $_.Id } |
            ForEach-Object { $_.Id })
        $cleanupFailed = $true
        Write-Output ("Cleanup FAILED: could not identify the Word this script started, so nothing was stopped. " +
            "New WINWORD processes since start: [" + ($newPidsNow -join ',') + "]. Check Task Manager.")
    }
}

# Exit code: 2 if cleanup is unconfirmed, else 1 if the check failed, else 0.
if ($cleanupFailed) { exit 2 }
if ($checkFailed) { exit 1 }
exit 0
