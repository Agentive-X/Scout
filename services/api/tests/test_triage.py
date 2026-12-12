from fastapi.testclient import TestClient

from services.api.app.main import app

client = TestClient(app)


def lead(**overrides) -> dict:
    base = {
        "name": "Avery Example",
        "email": "avery@example-corp.test",
        "company": "Example Corp",
        "role": "Director of Operations",
        "company_size": "201-1000",
        "country": "US",
        "message": "We want to evaluate a pilot for our team this quarter and migrate from spreadsheets.",
        "consent_to_contact": True,
    }
    base.update(overrides)
    return base


def triage(**overrides) -> dict:
    response = client.post("/api/v1/lead-triage", json={"lead": lead(**overrides)})
    assert response.status_code == 200, response.text
    return response.json()


def test_strong_lead_is_qualified_with_explained_score() -> None:
    result = triage()
    assert result["status"] == "qualified"
    assert result["score"] == sum(line["points"] for line in result["score_breakdown"])
    assert result["score"] >= 60
    assert "unsubscribe" in result["draft_reply"]
    assert "[booking link]" in result["draft_reply"]


def test_no_consent_blocks_contact_and_draft() -> None:
    result = triage(consent_to_contact=False)
    assert result["status"] == "do_not_contact"
    assert result["contact_allowed"] is False
    assert result["draft_reply"] is None


def test_opt_out_language_overrides_everything() -> None:
    result = triage(message="Please stop emailing me. Also send pricing.")
    assert result["status"] == "do_not_contact"
    assert result["draft_reply"] is None


def test_pricing_and_human_requests_go_to_a_person() -> None:
    result = triage(message="Can I talk to a human about pricing and contract terms?")
    assert result["status"] == "human_handoff"
    assert len(result["human_review_reasons"]) == 2
    assert "[booking link]" not in result["draft_reply"]


def test_weak_lead_is_nurture() -> None:
    result = triage(email="avery@gmail.com", role="Student", company_size="1-10", message="Just curious.")
    assert result["status"] == "nurture"


def test_custom_rubric_changes_country_fit() -> None:
    body = {"lead": lead(country="DE"), "rubric": {"target_countries": ["US"], "qualified_threshold": 95}}
    result = client.post("/api/v1/lead-triage", json=body).json()
    country_line = next(l for l in result["score_breakdown"] if l["criterion"].startswith("Country"))
    assert country_line["points"] == 0
    assert result["status"] == "nurture"


def test_invalid_email_and_unknown_fields_rejected() -> None:
    assert client.post("/api/v1/lead-triage", json={"lead": lead(email="nope")}).status_code == 422
    assert client.post("/api/v1/lead-triage", json={"lead": lead(), "send": True}).status_code == 422
