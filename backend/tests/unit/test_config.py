"""Unit tests for typed configuration parsing/validation."""

from __future__ import annotations

import pytest

from app.core.config import Environment, Settings

pytestmark = pytest.mark.unit


def test_cors_origins_parsed_from_comma_separated_string() -> None:
    settings = Settings(cors_origins="http://a.com, http://b.com ,")  # type: ignore[arg-type]
    assert settings.cors_origins == ["http://a.com", "http://b.com"]


def test_cors_origins_parsed_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    # Regression: pydantic-settings must not JSON-decode a comma-separated env
    # value for this list field (NoDecode + validator handle it).
    monkeypatch.setenv("DELPHI_CORS_ORIGINS", "http://a.com,http://b.com")
    settings = Settings()
    assert settings.cors_origins == ["http://a.com", "http://b.com"]


def test_cors_origins_accepts_list() -> None:
    settings = Settings(cors_origins=["http://a.com"])
    assert settings.cors_origins == ["http://a.com"]


def test_is_production_flag() -> None:
    assert Settings(environment=Environment.PRODUCTION).is_production
    assert not Settings(environment=Environment.DEVELOPMENT).is_production


def test_database_and_redis_urls_are_strings() -> None:
    settings = Settings()
    assert settings.database_url_str.startswith("postgresql+asyncpg://")
    assert settings.redis_url_str.startswith("redis://")
