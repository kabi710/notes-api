import pytest

from notes_api.config import ConfigError, load_config

DB_VARS = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]


@pytest.fixture(autouse=True)
def clean_db_env(monkeypatch):
    for name in DB_VARS:
        monkeypatch.delenv(name, raising=False)


def test_missing_password_fails_fast():
    with pytest.raises(ConfigError):
        load_config()


def test_empty_password_fails_fast(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "")
    with pytest.raises(ConfigError):
        load_config()


def test_defaults_applied_when_only_password_set(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "x")
    config = load_config()
    assert config["DB_HOST"] == "localhost"
    assert config["DB_PORT"] == 5432
    assert config["DB_NAME"] == "notes"
    assert config["DB_USER"] == "notes_user"


def test_environment_overrides_defaults_and_port_is_integer(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "x")
    monkeypatch.setenv("DB_HOST", "db")
    monkeypatch.setenv("DB_PORT", "6543")
    config = load_config()
    assert config["DB_HOST"] == "db"
    assert config["DB_PORT"] == 6543
