from fastapi.testclient import TestClient

from services.api.app.main import DEMO_LEAD, app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_demo_lead_returns_fixed_unsent_reply() -> None:
    response = client.get("/api/v1/demo-lead")

    assert response.status_code == 200
    assert response.json() == DEMO_LEAD.model_dump()
    assert response.json()["demo_id"] == "scout-synthetic-001"
    assert response.json()["qualification"].startswith("Not assessed.")
    assert any("unsent" in item for item in response.json()["limitations"])


def test_demo_api_does_not_accept_contact_or_lead_data() -> None:
    response = client.post(
        "/api/v1/demo-lead",
        json={"contact_name": "Example", "inquiry": "Example inquiry"},
    )

    assert response.status_code == 405


def test_demo_api_allows_only_local_development_origins() -> None:
    allowed = client.options(
        "/api/v1/demo-lead",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    rejected = client.options(
        "/api/v1/demo-lead",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert rejected.status_code == 400
