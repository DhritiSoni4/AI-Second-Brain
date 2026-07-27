from fastapi.testclient import TestClient
from app.main import app


def test_ingest_then_retrieve():
    with TestClient(app) as client:
        workspace = client.get("/api/workspaces").json()[0]
        created = client.post(f"/api/workspaces/{workspace['id']}/documents", json={"title": "Auth Notes", "content": "Decision: use FastAPI with Clerk authentication. PostgreSQL stores application data."})
        assert created.status_code == 201
        response = client.post(f"/api/workspaces/{workspace['id']}/chat", json={"question": "What handles authentication?"})
        assert response.status_code == 200
        assert response.json()["retrieval_count"] >= 1
