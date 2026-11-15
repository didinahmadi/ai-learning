import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import create_app

LOCAL_CLIENT = ("127.0.0.1", 50000)


@pytest.fixture
def settings() -> Settings:
    # _env_file=None: unit tests never read the developer's real api/.env.
    return Settings(_env_file=None, database_url=None)


@pytest.fixture
def client(settings: Settings) -> TestClient:
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app, client=LOCAL_CLIENT)
