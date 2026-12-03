<#
.SYNOPSIS
    Tests for shared/word_helper.ps1. Run from the repo root:
    powershell -NoProfile -ExecutionPolicy Bypass -File shared/test_word_helper.ps1

    1. PDF export from the telco-churn report succeeds and leaves no Word
       process started by the helper.
    2. A forced error (PDF path in a folder that does not exist) still ends
       with Word closed, and the helper exits with code 1.
    3. A Word process the helper did not start is left running, and the
       helper exits with code 0.

    Output PDFs go to the system temp folder, not the repo.
#>
$ErrorActionPreference = 'Stop'
$helper = Join-Path $PSScriptRoot 'word_helper.ps1'
$docx = Join-Path $PSScriptRoot '..\demos\telco-churn\report\report.docx'
$failures = 0

function Get-WordPids {
    @(Get-Process -Name WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
}

function Assert-True($condition, $label) {
    if ($condition) { Write-Output "PASS  $label" }
    else { Write-Output "FAIL  $label"; $script:failures++ }
}

# Test 1: PDF export, then no new Word left running.
# Why: the main use of the helper; Word must not linger and lock the .docx.
$pdfOut = Join-Path $env:TEMP 'word_helper_test.pdf'
Remove-Item $pdfOut -ErrorAction SilentlyContinue
$pidsBefore = Get-WordPids
& powershell -NoProfile -ExecutionPolicy Bypass -File $helper -DocxPath $docx -PdfPath $pdfOut
$code = $LASTEXITCODE
$leftover = @(Get-WordPids | Where-Object { $pidsBefore -notcontains $_ })
Assert-True ($code -eq 0) "test 1: export exit code 0"
Assert-True (Test-Path $pdfOut) "test 1: PDF written"
Assert-True ($leftover.Count -eq 0) "test 1: no Word left running (leftover: $($leftover -join ','))"

# Test 2: forced error mid-run, then Word still closed.
# Why: cleanup must work when the check fails, which is when orphans happen.
$badPdf = Join-Path $env:TEMP ('no-such-folder-' + [guid]::NewGuid() + '\out.pdf')
$pidsBefore = Get-WordPids
& powershell -NoProfile -ExecutionPolicy Bypass -File $helper -DocxPath $docx -PdfPath $badPdf
$code = $LASTEXITCODE
$leftover = @(Get-WordPids | Where-Object { $pidsBefore -notcontains $_ })
Assert-True ($code -eq 1) "test 2: forced error gives exit code 1"
Assert-True ($leftover.Count -eq 0) "test 2: no Word left running after the error (leftover: $($leftover -join ','))"

# Test 3: another Word process is not touched.
# Why: the helper must never stop a Word it did not start (e.g. Shay's own).
# Start a separate hidden Word in its own PowerShell process that holds it open.
# Only a Word that did not exist before the holder started counts as the
# stand-in, so the test never picks (or later stops) Shay's own Word.
$pidsBeforeHolder = Get-WordPids
$holder = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList @(
    '-NoProfile', '-Command',
    '$w = New-Object -ComObject Word.Application; Start-Sleep -Seconds 120')
$otherPid = $null
for ($i = 0; $i -lt 30 -and -not $otherPid; $i++) {
    Start-Sleep -Milliseconds 500
    $otherPid = Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
        Where-Object { $pidsBeforeHolder -notcontains $_.Id -and $_.StartTime -ge $holder.StartTime } |
        Select-Object -First 1 -ExpandProperty Id
}
Assert-True ([bool]$otherPid) "test 3: separate Word started (PID $otherPid)"
if ($otherPid) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File $helper -DocxPath $docx
    $code = $LASTEXITCODE
    Assert-True ($code -eq 0) "test 3: helper exit code 0"
    Assert-True ([bool](Get-Process -Id $otherPid -ErrorAction SilentlyContinue)) "test 3: separate Word $otherPid still running after the helper"
}

# Clean up test 3's own Word and holder (both started by this test).
if ($otherPid) { Stop-Process -Id $otherPid -Force -ErrorAction SilentlyContinue }
Stop-Process -Id $holder.Id -Force -ErrorAction SilentlyContinue
Remove-Item $pdfOut -ErrorAction SilentlyContinue

Write-Output "Failures: $failures"
exit $failures
