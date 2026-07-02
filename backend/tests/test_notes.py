import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.app.database import Base, engine, SessionLocal

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_note():
    response = client.post("/notes/", json={"title": "Test Note", "content": "Hello"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Note"
    assert data["content"] == "Hello"
    assert "id" in data


def test_list_notes():
    client.post("/notes/", json={"title": "Note 1"})
    client.post("/notes/", json={"title": "Note 2"})
    response = client.get("/notes/")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_note():
    res = client.post("/notes/", json={"title": "Test"})
    note_id = res.json()["id"]
    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test"


def test_get_note_not_found():
    response = client.get("/notes/999")
    assert response.status_code == 404


def test_update_note():
    res = client.post("/notes/", json={"title": "Old"})
    note_id = res.json()["id"]
    response = client.put(f"/notes/{note_id}", json={"title": "New", "content": "Updated"})
    assert response.status_code == 200
    assert response.json()["title"] == "New"


def test_delete_note():
    res = client.post("/notes/", json={"title": "Delete Me"})
    note_id = res.json()["id"]
    response = client.delete(f"/notes/{note_id}")
    assert response.status_code == 204


def test_search_notes():
    client.post("/notes/", json={"title": "Python Programming"})
    client.post("/notes/", json={"title": "Java Basics"})
    response = client.get("/notes/search/?q=Python")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Python Programming"


def test_create_note_empty_title():
    response = client.post("/notes/", json={"title": "", "content": "test"})
    assert response.status_code == 422
