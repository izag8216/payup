"""Tests for payup.pdf."""

from __future__ import annotations

from pathlib import Path

import pytest

from payup.models import Address, AppConfig, Invoice, LineItem
from payup.pdf import generate_pdf


@pytest.fixture
def invoice_usd() -> Invoice:
    return Invoice(
        invoice_number="INV-0042",
        client=Address(name="Client Corp", email="client@example.com"),
        sender=Address(name="My Business", email="me@example.com"),
        items=[
            LineItem(description="Development work", quantity=5, unit_price=100),
            LineItem(description="Code review", quantity=2, unit_price=75),
        ],
        tax_rate=0.10,
        notes="Payment via bank transfer.",
    )


class TestGeneratePDF:
    def test_generates_file(self, invoice_usd: Invoice, tmp_path: Path):
        config = AppConfig()
        out = tmp_path / "test_invoice.pdf"
        result = generate_pdf(invoice_usd, config, out)
        assert result.exists()
        assert result.stat().st_size > 0

    def test_pdf_starts_with_header(self, invoice_usd: Invoice, tmp_path: Path):
        config = AppConfig()
        out = tmp_path / "test_header.pdf"
        generate_pdf(invoice_usd, config, out)
        content = out.read_bytes()
        assert content[:5] == b"%PDF-"

    def test_japanese_labels(self, tmp_path: Path):
        pytest.importorskip("fpdf")
        from payup.pdf import _ensure_cjk_font
        if _ensure_cjk_font() is None:
            pytest.skip("CJK font not available")
        invoice = Invoice(
            invoice_number="INV-JP-001",
            client=Address(name="Client Corp"),
            sender=Address(name="My Business"),
            items=[LineItem(description="Web development", quantity=1, unit_price=50000)],
            currency="JPY",
            currency_symbol="\u00a5",
            tax_rate=0.10,
        )
        config = AppConfig(language="ja", currency_symbol="\u00a5")
        out = tmp_path / "test_ja.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()
        assert out.stat().st_size > 1000

    def test_no_tax(self, tmp_path: Path):
        invoice = Invoice(
            invoice_number="INV-NOTAX",
            client=Address(name="Client"),
            sender=Address(name="Me"),
            items=[LineItem(description="Service", quantity=1, unit_price=500)],
            tax_rate=0.0,
        )
        config = AppConfig()
        out = tmp_path / "test_notax.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()

    def test_with_notes(self, tmp_path: Path):
        invoice = Invoice(
            invoice_number="INV-NOTES",
            client=Address(name="Client"),
            sender=Address(name="Me"),
            items=[LineItem(description="Work", quantity=1, unit_price=100)],
            notes="Please pay within 30 days. Bank: XXX-XXXX.",
        )
        config = AppConfig()
        out = tmp_path / "test_notes.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()

    def test_no_sender_uses_config(self, tmp_path: Path):
        invoice = Invoice(
            invoice_number="INV-NOSENDER",
            client=Address(name="Client"),
            items=[LineItem(description="Work", quantity=1, unit_price=100)],
        )
        config = AppConfig(sender=Address(name="Config Sender", email="config@example.com"))
        out = tmp_path / "test_config_sender.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()

    def test_many_items(self, tmp_path: Path):
        items = [LineItem(description=f"Task {i}", quantity=1, unit_price=100 * i) for i in range(1, 16)]
        invoice = Invoice(
            invoice_number="INV-MANY",
            client=Address(name="Client"),
            sender=Address(name="Me"),
            items=items,
        )
        config = AppConfig()
        out = tmp_path / "test_many.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()

    def test_custom_accent_color(self, tmp_path: Path):
        invoice = Invoice(
            invoice_number="INV-COLOR",
            client=Address(name="Client"),
            sender=Address(name="Me"),
            items=[LineItem(description="Work", quantity=1, unit_price=100)],
        )
        config = AppConfig(accent_color=(180, 50, 50))
        out = tmp_path / "test_color.pdf"
        generate_pdf(invoice, config, out)
        assert out.exists()
