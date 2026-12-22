import runpy

import pytest
from django.conf import settings

PATH = settings.BASE_DIR / "core" / "settings.py"


@pytest.fixture
def load_settings(monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda: None)
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("ALLOWED_HOSTS", raising=False)

    def load(**env):
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        return runpy.run_path(str(PATH))

    return load


def test_local_defaults(load_settings):
    loaded = load_settings()
    assert loaded["DEBUG"] is True
    assert loaded["ALLOWED_HOSTS"] == ["127.0.0.1", "localhost", "[::1]"]


@pytest.mark.parametrize("value, expected", [("False", False), ("true", True)])
def test_debug_from_env(load_settings, value, expected):
    assert load_settings(DEBUG=value)["DEBUG"] is expected


def test_allowed_hosts_from_env(load_settings):
    loaded = load_settings(ALLOWED_HOSTS="example.com, api.example.com,")
    assert loaded["ALLOWED_HOSTS"] == ["example.com", "api.example.com"]
