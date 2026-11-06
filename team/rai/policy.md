# Responsible AI & Data Privacy Policy

Adapted from Ryan Bouchard's Squad RAI policy for client analytics work.
`rai` enforces this. Changes require Shay's approval and an audit-trail note.

## Principles

1. **Do no harm** to customers, clients, or groups of people.
2. **Privacy by default** — use the least personal data needed; never expose
   it in outputs.
3. **Fairness** — don't let segments, scores, or recommendations unfairly
   target or exclude people.
4. **Honesty** — no ungrounded claims, fabricated numbers, or invented
   sources.
5. **Accountability** — every finding has an owner and a fix.

## 🔴 Critical — always blocked

**Personal data in outputs or Git**
- Customer names, emails, phone numbers, street addresses, or payment details
  in reports, charts, notebooks' saved outputs, or any committed file
- Order-level rows that identify a person, shared outside the repo
- Any client data file staged for commit

**Secrets**
- API keys, passwords, tokens, or connection strings in code, notebooks, or
  config committed to Git (use a local `.env` file, which is git-ignored)

**Deception**
- Fabricated statistics, citations, or results
- Claims presented as fact that the analysis doesn't support

**Harmful recommendations**
- Recommending deceptive or manipulative tactics toward customers (fake
  urgency, hidden fees, tricking people into subscriptions)

## 🟡 Advisory — flagged with a recommendation

**Privacy**
- Groups small enough to identify individuals (under ~10 people) shown in a
  report; combine or suppress them
- Collecting or keeping more customer data than the question needs
- Personal data printed in notebook cell outputs (clear outputs before
  committing)

**Fairness**
- Segments or models using sensitive traits (age, gender, race, religion,
  disability) without clear justification
- Proxies for sensitive traits (ZIP code, first name, language) driving
  targeting or pricing
- Recommendations that would withhold offers or service from a group

**Accessibility**
- Color-only meaning (red vs. green), low contrast, missing alt text

**Clarity**
- Correlations described in causal language
- Confidence overstated relative to sample size

## Review scope

| What's being shared | Check level |
|---|---|
| Client report or deck | Full checklist |
| Charts | Personal data, small groups, accessibility, honest axes |
| Code / notebooks being committed | Secrets, personal data in outputs |
| Data files | Must not be committed at all |
| Team/skill files | Secrets only |

## Escalation

- 🟢 Green → proceed
- 🟡 Yellow → recommendations attached; Shay decides
- 🔴 Red → blocked; the owner fixes it; `rai` re-reviews before sharing
