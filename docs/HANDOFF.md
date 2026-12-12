# Scout handoff and plan

Last updated: 2026-12-12

## Source of truth

Public page: https://www.agentivex.online/agents/scout. Scout is the Sales Agent: answers inbound leads in minutes, researches accounts, writes outreach that references something real, books qualified meetings, keeps the CRM clean. Guardrails: honor opt-outs and sending limits, no pricing or contract commitments, hand off on request.

## Plan

| # | Step | Status |
|---|---|---|
| 1 | Fixed synthetic inbound example. | Done (earlier PR) |
| 2 | **Inbound triage** (`POST /api/v1/lead-triage`): consent and opt-out checked first (`do_not_contact`, no draft); "talk to a person" and pricing/contract topics route to `human_handoff`; explained 0-100 fit score from an overridable rubric; unsent draft reply with an opt-out line. | Done (PR feat/scout-lead-triage) |
| 3 | Rubric storage per workspace and an evaluation set of 50 synthetic leads with expected statuses. | Next |
| 4 | Account research from approved sources with citations shown next to each personalized line. | Next (needs source/provider approval) |
| 5 | Email sending with suppression list, daily limits, and per-message approval; calendar booking. | Blocked on owner (providers, consent records, sending domain) |
| 6 | CRM sync (create/update lead, log activity) with idempotency. | Blocked on owner (CRM choice) |

## Verification (2026-12-12)

- `python -m pytest services/api/tests`: 11 passed (4 existing + 7 new).
- `npm run build` in `apps/web` (includes typecheck): passed.
- Not verified: browser UI.

## Known gaps

- Keyword matching for opt-out, handoff, and pricing is English-only and can miss paraphrases; ambiguous cases should default to a person once real traffic exists.
- Default rubric weights are placeholders until the owner approves an ideal customer profile.

## Open decisions for the owner

1. Ideal customer profile and qualification threshold.
2. CRM, email, and calendar providers and scopes; consent record source.
