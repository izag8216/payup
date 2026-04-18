"""Test configuration and shared fixtures."""

from __future__ import annotations

from pathlib import Path
from typing import Generator

import pytest

from payup.models import Address, AppConfig, Invoice, LineItem


@pytest.fixture
def sample_address() -> Address:
    return Address(
        name="Test Client",
        line1="123 Test St",
        city="Tokyo",
        state="Tokyo",
        zip_code="100-0001",
        country="Japan",
        email="test@example.com",
    )


@pytest.fixture
def sample_sender() -> Address:
    return Address(
        name="Test Sender",
        line1="456 Dev Ave",
        city="Osaka",
        country="Japan",
        email="sender@example.com",
    )


@pytest.fixture
def sample_line_items() -> list[LineItem]:
    return [
        LineItem(description="Web development", quantity=10, unit_price=5000),
        LineItem(description="Server setup", quantity=1, unit_price=20000),
    ]


@pytest.fixture
def sample_invoice(sample_address: Address, sample_line_items: list[LineItem]) -> Invoice:
    return Invoice(
        invoice_number="INV-0001",
        client=sample_address,
        items=sample_line_items,
        currency="JPY",
        currency_symbol="\u00a5",
        tax_rate=0.10,
        notes="Thank you!",
    )


@pytest.fixture
def sample_config(sample_sender: Address) -> AppConfig:
    return AppConfig(sender=sample_sender, currency="JPY", currency_symbol="\u00a5")


@pytest.fixture
def tmp_config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect payup config to a temp directory."""
    monkeypatch.setattr("payup.config.DEFAULT_DIR", tmp_path / ".payup")
    monkeypatch.setattr("payup.config.CONFIG_FILE", tmp_path / ".payup" / "config.yml")
    monkeypatch.setattr("payup.storage.CLIENTS_FILE", tmp_path / ".payup" / "clients.json")
    monkeypatch.setattr("payup.storage.INVOICES_DIR", tmp_path / ".payup" / "invoices")
    return tmp_path / ".payup"
