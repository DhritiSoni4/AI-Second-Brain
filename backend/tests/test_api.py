def _ws(client) -> int:
    existing = client.get("/api/workspaces").json()
    return (
        existing[0]["id"] if existing else client.post("/api/workspaces", json={"name": "Main"}).json()["id"]
    )


def test_seed_ingest_search_and_cited_chat(client):
    ws = _ws(client)
    seeded = client.post(f"/api/workspaces/{ws}/seed").json()
    assert len(seeded) == 4 and all(r["chunks_created"] >= 1 for r in seeded)
    assert client.post(f"/api/workspaces/{ws}/seed").json() == []  # idempotent

    hits = client.get(f"/api/workspaces/{ws}/search", params={"q": "why did we choose Clerk"}).json()
    assert hits and hits[0]["title"] == "Auth decision record"

    chat = client.post(
        f"/api/workspaces/{ws}/chat", json={"question": "Why did we migrate to PostgreSQL?"}
    ).json()
    assert chat["mode"] == "extractive"
    assert chat["citations"][0]["title"] == "Database migration to PostgreSQL"
    assert chat["citations"][0]["cited"] is True
    assert "[1]" in chat["answer"]


def test_unrelated_question_returns_no_sources(client):
    ws = _ws(client)
    client.post(f"/api/workspaces/{ws}/seed")
    chat = client.post(f"/api/workspaces/{ws}/chat", json={"question": "zebra quokka"}).json()
    assert chat["citations"] == [] and "could not find" in chat["answer"]


def test_upload_validates_type_size_and_content(client):
    ws = _ws(client)
    url = f"/api/workspaces/{ws}/upload"
    ok = client.post(url, files={"file": ("notes.md", b"# Title\nWe decided to use Redis.", "text/markdown")})
    assert ok.status_code == 201 and ok.json()["chunks_created"] == 1 and ok.json()["memories_extracted"] >= 1
    assert client.post(url, files={"file": ("x.exe", b"abc", "application/octet-stream")}).status_code == 415
    assert client.post(url, files={"file": ("e.txt", b"   ", "text/plain")}).status_code == 422
    assert client.post(url, files={"file": ("b.txt", b"\xff\xfe\x00", "text/plain")}).status_code == 415
    assert client.post(url, files={"file": ("big.txt", b"a" * 1_000_001, "text/plain")}).status_code == 413


def test_delete_document_removes_its_chunks_from_search(client):
    ws = _ws(client)
    doc = client.post(
        f"/api/workspaces/{ws}/documents", json={"title": "Temp", "content": "Kubernetes operators"}
    ).json()
    assert client.get(f"/api/workspaces/{ws}/search", params={"q": "kubernetes"}).json()
    assert client.delete(f"/api/workspaces/{ws}/documents/{doc['document_id']}").status_code == 204
    assert client.get(f"/api/workspaces/{ws}/search", params={"q": "kubernetes"}).json() == []
    assert client.delete(f"/api/workspaces/{ws}/documents/{doc['document_id']}").status_code == 404


def test_workspaces_are_isolated_and_names_unique(client):
    first = _ws(client)
    second = client.post("/api/workspaces", json={"name": "Other"}).json()["id"]
    client.post(f"/api/workspaces/{first}/documents", json={"title": "A", "content": "Secret roadmap alpha"})
    assert client.get(f"/api/workspaces/{second}/search", params={"q": "roadmap"}).json() == []
    assert client.post("/api/workspaces", json={"name": "Other"}).status_code == 409
    assert client.get("/api/workspaces/999/stats").status_code == 404


def test_chat_history_is_persisted(client):
    ws = _ws(client)
    client.post(f"/api/workspaces/{ws}/chat", json={"question": "hello there"})
    assert [m["role"] for m in client.get(f"/api/workspaces/{ws}/messages").json()] == ["user", "assistant"]


def test_demo_mode_blocks_writes_but_allows_reading_and_chat(client, monkeypatch):
    ws = _ws(client)
    client.post(f"/api/workspaces/{ws}/seed")
    from app.core.config import get_settings

    monkeypatch.setenv("DEMO_MODE", "true")
    get_settings.cache_clear()
    assert client.get("/api/config").json() == {"demo": True}
    for response in (
        client.post(f"/api/workspaces/{ws}/documents", json={"title": "x", "content": "y"}),
        client.post(f"/api/workspaces/{ws}/upload", files={"file": ("a.md", b"hi", "text/markdown")}),
        client.post(f"/api/workspaces/{ws}/seed"),
        client.post("/api/workspaces", json={"name": "New"}),
        client.delete(f"/api/workspaces/{ws}/documents/1"),
    ):
        assert response.status_code == 403
    assert client.get(f"/api/workspaces/{ws}/search", params={"q": "clerk"}).json()
    assert client.post(f"/api/workspaces/{ws}/chat", json={"question": "why clerk?"}).status_code == 200
