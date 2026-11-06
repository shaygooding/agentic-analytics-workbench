---
name: retro
description: Run a short retrospective at the end of a project, or right after a reviewer or rai rejection, a broken script, or a round of heavy rework. Turns what went wrong into concrete, approved updates to agent files, skills, decisions, and team wisdom. Use when Shay says "retro", "what went wrong", "lessons learned", or a project wraps up.
---

# Retro

The coaching loop from Ryan's talk: after a project, ask what caused rework
and write it down so it doesn't happen again.

## When

- End of every project (required by `CLAUDE.md`)
- Immediately after a ❌ from `reviewer` or a 🔴 from `rai`
- After any session where Shay made many corrections

## Agenda (keep it short)

1. **What happened?** Facts only: what was asked, what was delivered, where
   time went. Check `COST_LOG.md` for usage.
2. **What caused rework?** For each correction Shay made or issue a reviewer
   found, find the root cause:
   - missing instruction → fix an agent file or skill
   - unclear plan → fix the lead's process
   - wrong data assumption → add to `DATA_NOTES.md` or a domain pack
   - method gap → new or updated method skill
3. **What should change?** Draft specific, small edits. Show each as
   before/after text.
4. **Get Shay's approval** for each edit. Nothing changes without it.
5. **Hand approved items to `scribe`**: decisions → `team/decisions.md`;
   lessons → `team/wisdom.md`; agent habits → "Learned preferences."

## Good vs. weak lessons

- Weak: "Be more careful with charts."
- Good: "**Pattern:** Sort horizontal bars by value. **Context:** Any category
  comparison, unless the categories have a natural order."

## Also ask

- Did any agent get spawned without need? Did cheaper models hold up?
  (Feeds the cost decision.)
- Is there a step we keep doing by hand that should become a script?
