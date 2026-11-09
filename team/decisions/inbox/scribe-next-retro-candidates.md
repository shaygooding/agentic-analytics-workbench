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
