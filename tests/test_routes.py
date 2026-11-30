import psycopg
import pytest

from notes_api import db

SECRET_DETAIL = "secret-internal-detail host=10.0.0.5"


def _raise_db_error(*args, **kwargs):
    raise psycopg.OperationalError(SECRET_DETAIL)


def _must_not_be_called(*args, **kwargs):
    raise AssertionError("database function should not have been called")


# ---------- liveness and readiness ----------


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_health_stays_ok_when_database_is_down(client, monkeypatch):
    monkeypatch.setattr(db, "check_db", _raise_db_error)
    assert client.get("/health").status_code == 200


def test_ready_returns_200_when_database_reachable(client, monkeypatch):
    monkeypatch.setattr(db, "check_db", lambda config: None)
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ready"}


def test_ready_returns_503_when_database_down(client, monkeypatch):
    monkeypatch.setattr(db, "check_db", _raise_db_error)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.get_json() == {"status": "unavailable"}


# ---------- creating notes ----------


def test_create_note_success_strips_whitespace(client, monkeypatch):
    saved = {}

    def fake_add_note(config, body):
        saved["body"] = body
        return {"id": 1, "body": body, "created_at": "2026-01-01T00:00:00+00:00"}

    monkeypatch.setattr(db, "add_note", fake_add_note)
    response = client.post("/notes", json={"body": "  hello  "})
    assert response.status_code == 201
    assert saved["body"] == "hello"
    assert response.get_json()["id"] == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"body": ""},
        {"body": "   "},
        {"body": 123},
        {"body": None},
        ["not", "an", "object"],
        "just a string",
    ],
)
def test_create_note_rejects_invalid_input(client, monkeypatch, payload):
    monkeypatch.setattr(db, "add_note", _must_not_be_called)
    response = client.post("/notes", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_note_rejects_malformed_json(client, monkeypatch):
    monkeypatch.setattr(db, "add_note", _must_not_be_called)
    response = client.post("/notes", data="{not json", content_type="application/json")
    assert response.status_code == 400


def test_create_note_rejects_too_long_body(client, monkeypatch):
    monkeypatch.setattr(db, "add_note", _must_not_be_called)
    response = client.post("/notes", json={"body": "x" * 501})
    assert response.status_code == 400


def test_create_note_accepts_maximum_length_body(client, monkeypatch):
    monkeypatch.setattr(
        db, "add_note", lambda config, body: {"id": 1, "body": body, "created_at": "t"}
    )
    response = client.post("/notes", json={"body": "x" * 500})
    assert response.status_code == 201


def test_create_note_returns_503_without_leaking_details(client, monkeypatch):
    monkeypatch.setattr(db, "add_note", _raise_db_error)
    response = client.post("/notes", json={"body": "hello"})
    assert response.status_code == 503
    assert SECRET_DETAIL not in response.get_data(as_text=True)


# ---------- listing notes ----------


def test_list_notes_returns_notes(client, monkeypatch):
    fake = [{"id": 2, "body": "b", "created_at": "t"}, {"id": 1, "body": "a", "created_at": "t"}]
    monkeypatch.setattr(db, "list_notes", lambda config: fake)
    response = client.get("/notes")
    assert response.status_code == 200
    assert response.get_json() == fake


def test_list_notes_returns_503_without_leaking_details(client, monkeypatch):
    monkeypatch.setattr(db, "list_notes", _raise_db_error)
    response = client.get("/notes")
    assert response.status_code == 503
    assert SECRET_DETAIL not in response.get_data(as_text=True)
