"""Tests for payup.models."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from payup.models import Address, AppConfig, ClientEntry, Invoice, LineItem


class TestAddress:
    def test_formatted_full(self):
        addr = Address(name="Acme", line1="1 Main St", city="Tokyo", state="Tokyo", zip_code="100-0001", country="JP", email="a@b.c", phone="03-1234")
        lines = addr.formatted()
        assert lines[0] == "Acme"
        assert "1 Main St" in lines
        assert "Tokyo, Tokyo 100-0001" in lines
        assert "a@b.c" in lines

    def test_formatted_minimal(self):
        addr = Address(name="Solo")
        assert addr.formatted() == ["Solo"]

    def test_formatted_no_state(self):
        addr = Address(name="X", city="Berlin", zip_code="10115", country="DE")
        lines = addr.formatted()
        assert "Berlin 10115" in lines


class TestLineItem:
    def test_amount_calculation(self):
        item = LineItem(description="Dev", quantity=5, unit_price=1000)
        assert item.amount == 5000.0

    def test_fractional_quantity(self):
        item = LineItem(description="Consulting", quantity=1.5, unit_price=200)
        assert item.amount == 300.0

    def test_negative_quantity_rejected(self):
        with pytest.raises(ValidationError):
            LineItem(description="Bad", quantity=-1, unit_price=100)

    def test_negative_price_rejected(self):
        with pytest.raises(ValidationError):
            LineItem(description="Bad", quantity=1, unit_price=-10)

    def test_zero_quantity_rejected(self):
        with pytest.raises(ValidationError):
            LineItem(description="Bad", quantity=0, unit_price=100)


class TestInvoice:
    def test_subtotal(self, sample_invoice: Invoice):
        assert sample_invoice.subtotal == 70000.0

    def test_tax_amount(self, sample_invoice: Invoice):
        assert sample_invoice.tax_amount == 7000.0

    def test_total(self, sample_invoice: Invoice):
        assert sample_invoice.total == 77000.0

    def test_default_due_date(self, sample_address: Address):
        inv = Invoice(
            invoice_number="T-001",
            client=sample_address,
            items=[LineItem(description="X", unit_price=100)],
            date=date(2026, 4, 18),
        )
        assert inv.due_date == date(2026, 5, 18)

    def test_tax_rate_out_of_range(self, sample_address: Address):
        with pytest.raises(ValidationError):
            Invoice(
                invoice_number="T-002",
                client=sample_address,
                items=[LineItem(description="X", unit_price=100)],
                tax_rate=1.5,
            )

    def test_empty_items_rejected(self, sample_address: Address):
        with pytest.raises(ValidationError):
            Invoice(
                invoice_number="T-003",
                client=sample_address,
                items=[],
            )

    def test_format_amount_prefix(self, sample_invoice: Invoice):
        sample_invoice.symbol_prefix = True
        sample_invoice.currency_symbol = "$"
        assert sample_invoice.format_amount(1234.5) == "$1,234.50"

    def test_format_amount_suffix(self, sample_address: Address):
        inv = Invoice(
            invoice_number="T-004",
            client=sample_address,
            items=[LineItem(description="X", unit_price=100)],
            currency_symbol=" EUR",
            symbol_prefix=False,
        )
        assert inv.format_amount(100.0) == "100.00 EUR"


class TestAppConfig:
    def test_defaults(self):
        cfg = AppConfig()
        assert cfg.currency == "USD"
        assert cfg.language == "en"
        assert cfg.accent_color == (41, 128, 185)
        assert cfg.next_invoice_number == 1
