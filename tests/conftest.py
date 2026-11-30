import pytest

from notes_api import create_app, db

TEST_CONFIG = {
    "TESTING": True,
    "DB_HOST": "db.invalid",
    "DB_PORT": 5432,
    "DB_NAME": "notes",
    "DB_USER": "test_user",
    "DB_PASSWORD": "not-a-real-password",
}


@pytest.fixture(autouse=True)
def forbid_real_database(monkeypatch):
    """Safety net: any test that tries to open a real DB connection fails loudly."""

    def _blocked(*args, **kwargs):
        raise AssertionError("Unit tests must not connect to a real database")

    monkeypatch.setattr(db, "_connect", _blocked)


@pytest.fixture
def client():
    app = create_app(test_config=TEST_CONFIG)
    return app.test_client()
