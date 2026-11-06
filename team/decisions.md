# Team Decisions

Standing decisions every agent follows. Read before starting work.
New proposals go in `team/decisions/inbox/` and are merged by `scribe` after
Shay approves.

Format: date · decision · why · decided by

---

### 2026-11-02 · Initial operating model
**Decision:** The main session coordinates; specialists own their domains
(see `CLAUDE.md` § 1). Plans are approved by Shay before work starts. Only
`viz` makes final charts. `reviewer` and `rai` must clear anything before
it's shared. `git` never changes the repository without Shay's explicit
go-ahead.
**Why:** Clear ownership and review gates prevent the "eager intern" problem
and keep results credible.
**By:** Shay

### 2026-11-02 · Client data never goes to GitHub
**Decision:** Raw and processed data stay local (`.gitignore`). Reports and
charts must not contain customer personal data.
**Why:** Client trust and privacy.
**By:** Shay

### 2026-11-02 · Start-high model tiers, measure, then adjust
**Decision:** Opus for lead, statistician, modeler, reviewer; Sonnet for viz,
writer, rai, git; Haiku for data-intake and scribe. Log usage per project and
revisit after the first few projects.
**Why:** Quality first while testing; cost data decides any downgrade.
**By:** Shay
