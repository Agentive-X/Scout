# Scout product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/scout.

## MVP implementation status

The current local prototype displays one fixed, generic inbound scenario and unsent reply for a fictional organization. The UI has no contact, lead, or customer data input, and the API only serves the static sample.

The prototype has no AI/model integration, external account research, email sending, CRM/calendar integration, meeting booking, authentication, or persistence. It makes no qualification, consent, or opt-out decisions and is not ready for customer use.

## Users and outcome

Sales assistant for inbound lead response, account research, personalized outreach, meeting booking, CRM hygiene, and follow-up.

## Target primary workflows

- Qualify inbound leads using approved criteria and route exceptions.
- Research an account and draft outreach grounded in current sources.
- Coordinate a meeting and synchronize an authorized CRM record.

## Prototype workflow

1. Load a fixed fictional inbound scenario from the local API.
2. Review a generic unsent response and explicit limitations.

This prototype does not implement lead qualification, account research, sending, booking, or CRM synchronization.

## Guardrails and non-goals

- Do not make pricing, discount, or contract commitments.
- Respect opt-outs, sending limits, consent, and channel rules; stop immediately on request.
- Hand conversations to a human when requested or when policy requires.

## Acceptance conditions

- The user can review inputs, evidence, output, and uncertainty before relying on consequential results.
- Every action is authorized for the current workspace and actor; cross-tenant access is denied and tested.
- External effects are disabled by default until the product owner approves a scoped policy and human-review path.
- Failures, incomplete data, and escalation are visible; retries do not duplicate irreversible work.
- Domain evaluation uses reviewed synthetic cases and named acceptance thresholds.

## Open product decisions

- Choose initial CRM, email, and calendar providers and their minimum scopes.
- Approve lead qualification, consent capture, sending limits, and human handoff criteria.
