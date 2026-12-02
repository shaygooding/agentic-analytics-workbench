# Candidates for the next retro (raised 2026-11-09, not yet approved)

**Status:** Candidates only. Nothing has been changed in any rule file (`.claude/agents/*.md`, `team/decisions.md`, `team/wisdom.md`). To be discussed at the next retro.

## Candidate 1: R2 gap (commits without an issue)

- **Gap:** R2 says the commit-message body comes from "the issue's Decision and Results sections". That does not cover commits that have no issue. Example: the Weekend 1 retro commit e41965a used the retro as its source.
- **Possible wording:** add "or the source doc when there is no issue".
- **Raised by:** reviewer (R2 check of e41965a).

## Candidate 2: existing-PR check (merged PRs)

- **Gap:** The step "check for an existing PR (`gh pr list --head <branch> --state all`); if one exists, stop" also stopped on a MERGED PR (#1).
- **Shay's clarification (2026-11-09):** "the existing-PR check stops only on an OPEN PR for the branch."
- **Possible wording for the git agent:** "Before `gh pr create`, stop only if an OPEN PR exists for the head branch; merged or closed PRs are history."
- **Raised by:** Shay.

## Candidate 3: commit trailer

- **Change (decided by Shay 2026-11-09, applies to all commits from now on):** the commit trailer is exactly `Co-Authored-By: Claude <noreply@anthropic.com>`, with no model name.
- **Why:** agents run on different models (git on Sonnet, the coordinator on Opus), so each agent's attribution reminder names a different model. A model-specific trailer led to a false claim in retro error #4.
- **Already in effect:** commits from the retro-candidates commit onward use it. Earlier commits (72bee88, 4fed952, f59bcbd, 79e324c, e41965a) used "Claude Opus 5.5" and are not rewritten.
- **For the next retro:** record it in .claude/agents/git.md as a learned preference (not changed now).
- **Raised by:** Shay.

## Note: PR #3 merged on its own (2026-11-09)
- **What happened:** Shay merged PR #3 (the 3 team-log commits 83d6142, 56cbc0c, deebad2: retro inbox and error #4 correction) on its own, intentionally, at 2026-11-09 19:30 UTC. The commits had passed R2 checks before commit.
- **Stale line:** the Weekend 1 handoff assumed those 3 commits would ride in the Weekend 2 PR. Its Step 8 line ("also carries the 3 team-log commits") is now out of date. Not a problem; update the handoff when it's next used.
- **Raised by:** Shay.

## Candidate 4: check for merged PRs before a sync step
- **Candidate:** when a handoff names a sync step, the git agent checks for merged PRs first (e.g. `git fetch origin` + `gh pr list --head <branch> --state merged`, and compare the expected origin/main tip with the real one) before checkout/pull/merge.
- **Evidence:** in Weekend 2 Step 0 the git agent fetched first and stopped when origin/main had moved from the expected 9cf2e18 to 7aa3837 (PR #3). That caught the mismatch before any merge was made.
- **Outcome:** Shay chose fast-forward only: main and the feature branch both at 7aa3837, no merge commit.
- **Raised by:** Shay.
