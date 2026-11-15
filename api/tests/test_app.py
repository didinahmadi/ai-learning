import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app import db
from app.config import Settings, get_settings
from app.main import create_app

FAKE_URL = "postgresql://postgres:super-secret-pw@db.example.invalid:5432/postgres"


def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
def test_loopback_clients_allowed(settings, host):
    client = TestClient(create_app(settings), client=(host, 50000))
    assert client.get("/health").status_code == 200


@pytest.mark.parametrize("host", ["192.168.1.20", "10.0.0.5", "testclient"])
def test_remote_clients_rejected(settings, host):
    client = TestClient(create_app(settings), client=(host, 50000))
    response = client.get("/health")
    assert response.status_code == 403
    assert "local" in response.json()["detail"]


def test_remote_access_can_be_enabled_explicitly():
    settings = Settings(_env_file=None, allow_remote_access=True)
    client = TestClient(create_app(settings), client=("192.168.1.20", 50000))
    assert client.get("/health").status_code == 200


def test_db_health_not_configured(client):
    response = client.get("/health/db")
    assert response.status_code == 503
    assert "DATABASE_URL" in response.json()["detail"]


def test_db_health_unreachable_does_not_leak_secret():
    settings = Settings(_env_file=None, database_url=SecretStr(FAKE_URL))
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings
    response = TestClient(app, client=("127.0.0.1", 1)).get("/health/db")
    assert response.status_code == 503
    assert response.json() == {"detail": "Could not connect to the database"}
    assert "super-secret-pw" not in response.text


def test_db_health_ok(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.health.check_database",
        lambda _s: {"pgvector_version": "0.8.0", "missing_tables": []},
    )
    response = client.get("/health/db")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_db_health_reports_incomplete_schema(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.health.check_database",
        lambda _s: {"pgvector_version": None, "missing_tables": ["book_chunks"]},
    )
    body = client.get("/health/db").json()
    assert body["status"] == "schema_incomplete"
    assert body["missing_tables"] == ["book_chunks"]


def test_settings_repr_hides_database_password():
    settings = Settings(_env_file=None, database_url=SecretStr(FAKE_URL))
    assert "super-secret-pw" not in repr(settings)


def test_settings_defaults():
    settings = Settings(_env_file=None)
    assert settings.max_upload_mb == 20
    assert settings.max_pdf_pages == 30
    assert settings.allow_remote_access is False
    assert db.EXPECTED_TABLES == ("books", "book_chunks")
