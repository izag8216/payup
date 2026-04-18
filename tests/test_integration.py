"""Integration tests for payup end-to-end flow."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from payup.cli import main
from payup.config import load_config
from payup.models import Address, AppConfig, Invoice, LineItem
from payup.pdf import generate_pdf
from payup.storage import list_invoices, save_invoice


class TestE2EFlow:
    def test_init_generate_list_total(self, tmp_path: Path, tmp_config_dir: Path):
        runner = CliRunner()

        # 1. Init
        result = runner.invoke(main, ["init"])
        assert result.exit_code == 0

        # 2. Add client
        result = runner.invoke(main, ["client", "add", "acme", "--name", "Acme Corp", "--email", "billing@acme.com"])
        assert result.exit_code == 0

        # 3. Generate invoice
        inv_data = {
            "invoice_number": "INV-E2E-001",
            "date": "2026-04-18",
            "client": {"name": "Acme Corp", "email": "billing@acme.com"},
            "items": [
                {"description": "Web development", "quantity": 10, "unit_price": 5000},
                {"description": "Code review", "quantity": 2, "unit_price": 3000},
            ],
            "currency": "JPY",
            "currency_symbol": "\u00a5",
            "tax_rate": 0.10,
            "notes": "Bank transfer to XXX-XXXX.",
        }
        inv_file = tmp_path / "e2e_inv.json"
        inv_file.write_text(json.dumps(inv_data), encoding="utf-8")
        out = tmp_path / "e2e_invoice.pdf"

        result = runner.invoke(main, ["generate", "--from", str(inv_file), "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()
        assert out.stat().st_size > 1000

        # 4. List invoices
        result = runner.invoke(main, ["list"])
        assert result.exit_code == 0

        # 5. Total
        result = runner.invoke(main, ["total"])
        assert result.exit_code == 0

    def test_generate_with_japanese(self, tmp_path: Path, tmp_config_dir: Path):
        from payup.pdf import _ensure_cjk_font
        if _ensure_cjk_font() is None:
            pytest.skip("CJK font not available")
        runner = CliRunner()
        runner.invoke(main, ["init"])

        inv_data = {
            "invoice_number": "INV-JP-001",
            "date": "2026-04-18",
            "client": {"name": "Test Client"},
            "sender": {"name": "Test Sender"},
            "items": [{"description": "Development", "quantity": 5, "unit_price": 10000}],
            "currency": "JPY",
            "currency_symbol": "\u00a5",
            "tax_rate": 0.10,
        }
        inv_file = tmp_path / "jp_inv.json"
        inv_file.write_text(json.dumps(inv_data), encoding="utf-8")
        out = tmp_path / "jp_invoice.pdf"

        result = runner.invoke(main, ["generate", "--from", str(inv_file), "-o", str(out), "--lang", "ja"])
        assert result.exit_code == 0
        assert out.exists()

    def test_generate_with_client_reference(self, tmp_path: Path, tmp_config_dir: Path):
        runner = CliRunner()
        runner.invoke(main, ["init"])
        runner.invoke(main, ["client", "add", "acme", "--name", "Acme Corp", "--email", "a@b.c"])

        inv_data = {
            "invoice_number": "INV-REF-001",
            "date": "2026-04-18",
            "client": "acme",
            "client_id": "acme",
            "items": [{"description": "Service", "unit_price": 50000}],
        }
        inv_file = tmp_path / "ref_inv.json"
        inv_file.write_text(json.dumps(inv_data), encoding="utf-8")
        out = tmp_path / "ref_invoice.pdf"

        result = runner.invoke(main, ["generate", "--from", str(inv_file), "-o", str(out)])
        assert result.exit_code == 0


class TestPDFContent:
    def test_file_size_reasonable(self, tmp_path: Path):
        invoice = Invoice(
            invoice_number="INV-SIZE",
            client=Address(name="Client"),
            sender=Address(name="Sender"),
            items=[LineItem(description="Work", quantity=1, unit_price=100)],
        )
        config = AppConfig()
        out = tmp_path / "size.pdf"
        generate_pdf(invoice, config, out)
        assert 1000 < out.stat().st_size < 100000

    def test_multiple_invoices_same_year(self, tmp_path: Path, tmp_config_dir: Path):
        for i in range(3):
            inv = Invoice(
                invoice_number=f"INV-MULTI-{i:03d}",
                date=__import__("datetime").date(2026, 4, 18),
                client=Address(name="Client"),
                items=[LineItem(description=f"Task {i}", unit_price=100 * (i + 1))],
            )
            save_invoice(inv)

        invoices = list_invoices(2026)
        assert len(invoices) == 3
