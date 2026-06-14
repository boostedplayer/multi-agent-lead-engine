import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_lead(client):
    response = await client.post("/crm/leads", json={
        "name": "Alice Chen",
        "email": "alice@example.com",
        "company_name": "Example Corp",
        "website": "https://example.com",
        "industry": "Technology",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["company_name"] == "Example Corp"
    assert data["status"] == "New"
    assert "lead_id" in data


@pytest.mark.asyncio
async def test_get_lead(client):
    create_resp = await client.post("/crm/leads", json={
        "name": "Bob Wilson",
        "email": "bob@testco.com",
        "company_name": "TestCo",
    })
    lead_id = create_resp.json()["lead_id"]

    response = await client.get(f"/crm/leads/{lead_id}")
    assert response.status_code == 200
    assert response.json()["lead_id"] == lead_id


@pytest.mark.asyncio
async def test_get_nonexistent_lead(client):
    response = await client.get("/crm/leads/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_score_before_processing(client):
    create_resp = await client.post("/crm/leads", json={
        "name": "Test User",
        "email": "test@example.com",
        "company_name": "UnprocessedCo",
    })
    lead_id = create_resp.json()["lead_id"]
    response = await client.get(f"/crm/leads/{lead_id}/score")
    assert response.status_code == 404


def test_workflow_routing():
    """Unit test: verify routing logic without LLM calls."""
    from app.graph.workflow import _route

    hot_state = {
        "lead_id": 1, "company_name": "Test", "lead_name": None, "lead_email": None,
        "website": None, "industry": None, "research_summary": None, "pain_points": [],
        "lead_score": 85, "lead_category": "Hot", "scoring_reason": None,
        "email_subject": None, "email_body": None, "crm_updated": False, "final_response": None,
    }
    assert _route(hot_state) == "email"

    warm_state = {**hot_state, "lead_score": 55, "lead_category": "Warm"}
    assert _route(warm_state) == "email"

    cold_state = {**hot_state, "lead_score": 20, "lead_category": "Cold"}
    assert _route(cold_state) == "crm_update"

    none_state = {**hot_state, "lead_score": None, "lead_category": None}
    assert _route(none_state) == "crm_update"
