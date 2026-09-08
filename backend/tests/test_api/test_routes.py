from fastapi.testclient import TestClient

from app.main import app
from app.runtime.seed import seed_if_empty
from app.store.repository import get_store


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_subscribe_and_count():
    response = client.post("/api/v1/subscribers", json={"email": "nayan@thecontextwindow.ai"})
    assert response.status_code == 200
    count = client.get("/api/v1/subscribers/count")
    assert count.json()["active_subscribers"] >= 1


def test_subscribe_rejects_bad_email():
    response = client.post("/api/v1/subscribers", json={"email": "not-an-email"})
    assert response.status_code == 422


def test_archives_after_seed():
    seed_if_empty()
    response = client.get("/api/v1/archives")
    assert response.status_code == 200
    rows = response.json()
    assert isinstance(rows, list)
    if rows:
        detail = client.get(f"/api/v1/archives/{rows[0]['edition_number']}")
        assert detail.status_code == 200
        body = detail.json()
        assert body["sections"]
        assert body["title"]


def test_meta_and_suggestions():
    meta = client.get("/api/v1/meta")
    assert meta.status_code == 200
    assert meta.json()["name"] == "The Context Window"
    suggestions = client.get("/api/v1/focus/suggestions")
    assert len(suggestions.json()["suggestions"]) >= 5


def test_unsubscribe_flow():
    store = get_store()
    row = store.upsert_subscriber("leave@example.com")
    response = client.post("/api/v1/subscribers/unsubscribe", json={"token": row["unsubscribe_token"]})
    assert response.status_code == 200
    assert response.json()["status"] == "unsubscribed"
