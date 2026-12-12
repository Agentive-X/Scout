# Scout

![Scout logo](https://www.agentivex.online/agent-logos/scout.png)

**Sales Agent by [AgentiveX](https://www.agentivex.online/)**

Scout's product direction is inbound lead qualification, account research, and reviewed outreach. This repository currently contains a local synthetic prototype that previews one fixed, generic inbound scenario and reply.

See [docs/HANDOFF.md](docs/HANDOFF.md) for the current plan and status, including inbound lead triage (`POST /api/v1/lead-triage`).

## Prototype boundary

- The API returns one fixed synthetic example. The UI has no contact details, lead forms, customer lists, or free-text input.
- No real lead or personal data is accepted, stored, or transmitted.
- No AI/model, external research, email sending, CRM, calendar, meeting booking, authentication, or persistence is implemented.
- The reply is an unpublished sample, not personalized outreach. Respect consent, opt-outs, sending limits, and human handoff before any future outreach.

[Meet Scout](https://www.agentivex.online/agents/scout)

## Local development

Requirements: Node.js 22+ and Python 3.11+.

Create a Python virtual environment and install the pinned API/test dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services\api\requirements.txt
```

Start the API in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --reload --host 127.0.0.1 --port 8000
```

Install and start the web app in another terminal:

```powershell
npm ci --prefix apps\web
npm run dev --prefix apps\web
```

Open the local Vite URL printed in the terminal. The API listens only on loopback.

## Checks

```powershell
.\.venv\Scripts\python.exe -m pytest services\api\tests
npm ci --prefix apps\web
npm run build --prefix apps\web
```

## Engineering documentation

- [Product overview](docs/product/overview.md)
- [Architecture](docs/architecture/overview.md)
- [Security baseline](docs/security/baseline.md)
- [Operations readiness](docs/operations/readiness.md)
- [Contributing](CONTRIBUTING.md)
- [Security reporting](SECURITY.md)
