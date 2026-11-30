# Operations readiness

## Current status

Scout has a local synthetic-demo UI and API with focused tests and CI. There is no deployment configuration, authentication, persistence, external research, messaging integration, production support model, or production readiness assessment. The prototype cannot contact prospects or create meetings.

## Before any production launch

- Assign service, security, privacy, and domain owners; approve data flows and retention/deletion.
- Document environments, configuration names, secret sources, deployment steps, and access boundaries.
- Define SLOs, health/readiness checks, dashboards, alerts, support escalation, and cost limits.
- Exercise backup restoration, incident response, credential revocation, rollback, and provider outage behavior.
- Validate accessibility and user-visible escalation/approval flows.
- Complete product-specific safety, security, and domain acceptance in a non-production environment.
- Confirm production external actions are disabled until required approvals and guardrails are proven.

## Runbook links

No production runbook exists. Local setup and checks are documented in the repository [README](../../README.md); deployment and incident-response documentation remain phase gates.

## Release status

Do not infer production readiness from a successful build, a marketing page, or a passing local test. Record evidence, reviewers, known limitations, and rollback criteria for each release.
