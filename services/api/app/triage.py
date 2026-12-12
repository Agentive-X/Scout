"""Deterministic inbound-lead triage with an explicit, reviewable rubric.

Order matters: contact permission is decided first, then human-handoff and
commitment checks, then fit scoring. Scout drafts replies but never sends them.
"""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

FREE_EMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "live.com", "icloud.com", "aol.com", "proton.me", "protonmail.com", "gmx.com",
}
OPT_OUT_PATTERN = re.compile(
    r"\b(unsubscribe|opt[- ]?out"
    r"|(?:stop|quit) (?:emailing|contacting|messaging|sending|calling|texting)"
    r"|(?:do not|don't|dont|never) (?:contact|email|reach out|call|message|text)"
    r"|remove (?:me|my (?:email|address|details|number|data))"
    r"|take me off"
    r"|no more (?:emails?|messages?|calls?|contact))\b",
    re.IGNORECASE,
)
HUMAN_PATTERN = re.compile(
    r"\b(?:(?:speak|talk|chat) (?:to|with) (?:a |an |the |your |someone (?:from|on) )?"
    r"(?:human|person|someone|real person|sales(?:person)?(?: team| rep)?|representative|rep|team)"
    r"|call me|give me a call|phone call|someone from (?:your )?sales)\b",
    re.IGNORECASE,
)
COMMITMENT_PATTERN = re.compile(
    r"\b(pric(?:e|es|ing)|quote|cost(?:s)?|how much|discount|contract|msa|terms|invoice|refund|sla)\b", re.IGNORECASE
)
URGENCY_PATTERN = re.compile(r"\b(asap|urgent|this (?:week|month|quarter)|deadline|right away)\b", re.IGNORECASE)

TRIAGE_LIMITATIONS = [
    "Scores come only from the submitted form and the rubric shown; Scout did not research the account.",
    "The reply is an unsent draft. Scout sent no email and changed no CRM or calendar record.",
    "Scout makes no pricing, contract, or delivery commitments; those questions go to a person.",
]

SizeBucket = Literal["1-10", "11-50", "51-200", "201-1000", "1000+", "unknown"]


class Rubric(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_company_sizes: list[SizeBucket] = Field(default=["51-200", "201-1000", "1000+"], max_length=6)
    target_role_keywords: list[str] = Field(
        default=["head", "director", "vp", "chief", "founder", "owner", "manager", "lead"], max_length=30
    )
    target_countries: list[str] = Field(default=[], max_length=50, description="ISO country codes; empty means any.")
    interest_keywords: list[str] = Field(
        default=["demo", "trial", "pilot", "evaluate", "budget", "replace", "migrate", "integration", "team"],
        max_length=30,
    )
    qualified_threshold: int = Field(default=60, ge=0, le=100)


class InboundLead(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    company: str = Field(default="", max_length=160)
    role: str = Field(default="", max_length=120)
    company_size: SizeBucket = "unknown"
    country: str = Field(default="", max_length=2)
    message: str = Field(min_length=1, max_length=5_000)
    consent_to_contact: bool


class TriageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lead: InboundLead
    rubric: Rubric = Rubric()


class ScoreLine(BaseModel):
    criterion: str
    points: int
    max_points: int
    evidence: str


class LeadTriage(BaseModel):
    status: Literal["do_not_contact", "human_handoff", "qualified", "nurture"]
    contact_allowed: bool
    score: int
    score_breakdown: list[ScoreLine]
    human_review_reasons: list[str]
    draft_reply: str | None
    limitations: list[str]


def _score(lead: InboundLead, rubric: Rubric) -> list[ScoreLine]:
    lines: list[ScoreLine] = []
    size_hit = lead.company_size in rubric.target_company_sizes
    lines.append(ScoreLine(criterion="Company size in target range", points=25 if size_hit else 0, max_points=25,
                           evidence=f"Reported size: {lead.company_size}"))
    role = lead.role.casefold()
    role_hit = next((k for k in rubric.target_role_keywords if k.casefold() in role.split() or k.casefold() in role), None)
    lines.append(ScoreLine(criterion="Role matches buyer keywords", points=20 if role_hit else 0, max_points=20,
                           evidence=f"Role '{lead.role or 'not given'}'" + (f" matched '{role_hit}'" if role_hit else "")))
    countries = {c.upper() for c in rubric.target_countries}
    country_hit = not countries or lead.country.upper() in countries
    lines.append(ScoreLine(criterion="Country in served markets", points=10 if country_hit else 0, max_points=10,
                           evidence="Any country accepted" if not countries else f"Country: {lead.country or 'not given'}"))
    domain = lead.email.split("@", 1)[1].casefold()
    business = domain not in FREE_EMAIL_DOMAINS
    lines.append(ScoreLine(criterion="Business email domain", points=15 if business else 0, max_points=15,
                           evidence=f"Domain: {domain}"))
    message = lead.message.casefold()
    interests = [k for k in rubric.interest_keywords if re.search(rf"\b{re.escape(k.casefold())}", message)]
    interest_points = min(20, 7 * len(interests))
    lines.append(ScoreLine(criterion="Buying-intent terms in message", points=interest_points, max_points=20,
                           evidence=", ".join(interests) or "None found"))
    urgent = bool(URGENCY_PATTERN.search(lead.message))
    lines.append(ScoreLine(criterion="Stated timeline", points=10 if urgent else 0, max_points=10,
                           evidence="Timeline mentioned" if urgent else "No timeline mentioned"))
    return lines


def _draft_reply(lead: InboundLead, interests: str, needs_person: bool) -> str:
    first_name = lead.name.split()[0]
    about = f" about {interests}" if interests and interests != "None found" else ""
    company = f" at {lead.company}" if lead.company else ""
    next_step = (
        "A member of our team will reply personally to the questions in your message."
        if needs_person
        else "If it helps, you can pick a time that suits you here: [booking link]."
    )
    return (
        f"Hi {first_name},\n\n"
        f"Thanks for reaching out{about}. I'd like to understand what you and the team{company} "
        f"are hoping to achieve so we can point you to the right next step.\n\n"
        f"{next_step}\n\n"
        "Best regards,\n[Your name]\n\n"
        "If you'd prefer not to hear from us, reply \"unsubscribe\" and we won't contact you again."
    )


def triage_lead(request: TriageRequest) -> LeadTriage:
    lead, rubric = request.lead, request.rubric
    breakdown = _score(lead, rubric)
    score = sum(line.points for line in breakdown)

    if not lead.consent_to_contact or OPT_OUT_PATTERN.search(lead.message):
        reason = "No consent to contact was given." if not lead.consent_to_contact else "The message asks not to be contacted."
        return LeadTriage(status="do_not_contact", contact_allowed=False, score=score, score_breakdown=breakdown,
                          human_review_reasons=[reason], draft_reply=None, limitations=TRIAGE_LIMITATIONS)

    reasons: list[str] = []
    if HUMAN_PATTERN.search(lead.message):
        reasons.append("The lead asked to speak with a person.")
    if match := COMMITMENT_PATTERN.search(lead.message):
        reasons.append(f"The message mentions '{match.group(0)}'; pricing and contract questions need a person.")

    interests = breakdown[4].evidence
    if reasons:
        status: Literal["human_handoff", "qualified", "nurture"] = "human_handoff"
    else:
        status = "qualified" if score >= rubric.qualified_threshold else "nurture"
    return LeadTriage(status=status, contact_allowed=True, score=score, score_breakdown=breakdown,
                      human_review_reasons=reasons, draft_reply=_draft_reply(lead, interests, bool(reasons)),
                      limitations=TRIAGE_LIMITATIONS)
