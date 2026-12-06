"""Tests for Terry's personal homepage (Flask test client, temp SQLite DB)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


def make_client(tmp_path):
    app = create_app({"DATABASE": os.path.join(tmp_path, "test.db"), "TESTING": True})
    return app.test_client()


def test_index_serves_homepage(tmp_path):
    client = make_client(tmp_path)
    r = client.get("/")
    assert r.status_code == 200
    assert "Terry" in r.get_data(as_text=True)
    assert "app.js" in r.get_data(as_text=True)


def test_projects_seeded_with_real_projects(tmp_path):
    client = make_client(tmp_path)
    r = client.get("/api/projects")
    assert r.status_code == 200
    projects = r.get_json()
    assert len(projects) == 5
    slugs = [p["slug"] for p in projects]
    assert slugs == ["image-tools", "image-compress", "todo-app", "converter", "grok-chat"]
    for p in projects:
        assert p["url"].startswith("https://github.com/ruilin212/")
        assert p["title"] and p["description"]


def test_posts_seeded_with_one_post(tmp_path):
    client = make_client(tmp_path)
    r = client.get("/api/posts")
    assert r.status_code == 200
    posts = r.get_json()
    assert len(posts) == 1
    assert "图片" in posts[0]["title"] or "小工具" in posts[0]["body"]


def test_contact_saves_message(tmp_path):
    client = make_client(tmp_path)
    r = client.post(
        "/api/contact",
        json={"name": "访客", "email": "a@example.com", "message": "你好！"},
    )
    assert r.status_code == 201
    assert r.get_json()["ok"] is True
    assert r.get_json()["id"]


def test_contact_requires_name_and_message(tmp_path):
    client = make_client(tmp_path)
    assert client.post("/api/contact", json={"name": "", "message": "hi"}).status_code == 400
    assert client.post("/api/contact", json={"name": "访客", "message": ""}).status_code == 400
    assert client.post("/api/contact", json={}).status_code == 400


def test_visits_counter_increments(tmp_path):
    client = make_client(tmp_path)
    assert client.get("/api/visits").get_json()["visits"] == 0
    assert client.post("/api/visits", json={"path": "/"}).get_json()["visits"] == 1
    assert client.post("/api/visits", json={"path": "/"}).get_json()["visits"] == 2
    assert client.get("/api/visits").get_json()["visits"] == 2
