import pytest
from fastapi.testclient import TestClient
from main import app, teams_store


@pytest.fixture(autouse=True)
def clear_store():
    teams_store.clear()
    yield
    teams_store.clear()


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["teams_count"] == 0


def test_root():
    response = client.get("/")
    assert response.status_code == 200


def test_create_team():
    response = client.post("/teams", json={"name": "Alpha"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Alpha"
    assert "id" in data
    assert "created_at" in data


def test_create_team_duplicate_name():
    client.post("/teams", json={"name": "Alpha"})
    response = client.post("/teams", json={"name": "Alpha"})
    assert response.status_code == 400


def test_create_team_duplicate_name_case_insensitive():
    client.post("/teams", json={"name": "Alpha"})
    response = client.post("/teams", json={"name": "alpha"})
    assert response.status_code == 400


def test_list_teams_empty():
    response = client.get("/teams")
    assert response.status_code == 200
    assert response.json() == []


def test_list_teams():
    client.post("/teams", json={"name": "Alpha"})
    client.post("/teams", json={"name": "Beta"})
    response = client.get("/teams")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_team():
    created = client.post("/teams", json={"name": "Alpha"}).json()
    response = client.get(f"/teams/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_team_not_found():
    response = client.get("/teams/nonexistent-id")
    assert response.status_code == 404


def test_delete_team():
    created = client.post("/teams", json={"name": "Alpha"}).json()
    response = client.delete(f"/teams/{created['id']}")
    assert response.status_code == 200
    assert client.get(f"/teams/{created['id']}").status_code == 404


def test_delete_team_not_found():
    response = client.delete("/teams/nonexistent-id")
    assert response.status_code == 404


def test_health_reflects_team_count():
    client.post("/teams", json={"name": "Alpha"})
    client.post("/teams", json={"name": "Beta"})
    response = client.get("/health")
    assert response.json()["teams_count"] == 2
