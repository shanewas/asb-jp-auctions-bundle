"""Shared pytest fixtures."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
FIXTURE_NOW = datetime(2024, 6, 15, 12, 0, 0)


@pytest.fixture
def fixture_now() -> datetime:
    return FIXTURE_NOW


@pytest.fixture
def yahoo_search_html() -> str:
    return (FIXTURES / "yahoo_search.html").read_text(encoding="utf-8")


@pytest.fixture
def yahoo_item_html() -> str:
    return (FIXTURES / "yahoo_item.html").read_text(encoding="utf-8")


@pytest.fixture
def mercari_search_html() -> str:
    return (FIXTURES / "mercari_search.html").read_text(encoding="utf-8")


@pytest.fixture
def mercari_item_html() -> str:
    return (FIXTURES / "mercari_item.html").read_text(encoding="utf-8")