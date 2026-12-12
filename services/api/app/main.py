from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .triage import LeadTriage, TriageRequest, triage_lead


class DemoLead(BaseModel):
    demo_id: str
    lead_summary: str
    qualification: str
    draft_reply: str
    limitations: list[str]


DEMO_LEAD = DemoLead(
    demo_id="scout-synthetic-001",
    lead_summary="A fictional organization asked for more information about a service.",
    qualification="Not assessed. Qualification criteria have not been approved.",
    draft_reply=(
        "Thanks for getting in touch. We would be happy to learn more about "
        "your goals. A member of our team can follow up."
    ),
    limitations=[
        "This is a fixed synthetic scenario, not account research or personalization.",
        "No consent, opt-out, or qualification decision is inferred.",
        "The draft is unsent; no email, CRM, calendar, or meeting action is available.",
    ],
)

app = FastAPI(
    title="Scout Synthetic Demo API",
    version="0.2.0",
    description="Local-only API for inbound-lead triage with an explicit rubric. Nothing is sent.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/healthz")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/demo-lead", response_model=DemoLead)
def get_demo_lead() -> DemoLead:
    return DEMO_LEAD


@app.post("/api/v1/lead-triage", response_model=LeadTriage)
def create_lead_triage(request: TriageRequest) -> LeadTriage:
    return triage_lead(request)
