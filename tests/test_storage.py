"""Tests for payup.storage."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from payup.models import Address, ClientEntry, Invoice, LineItem
from payup.storage import (
    add_client,
    get_client,
    list_invoices,
    load_invoice_file,
    remove_client,
    save_invoice,
)


class TestClientStorage:
    def test_add_and_get(self, tmp_config_dir: Path):
        entry = ClientEntry(id="acme", address=Address(name="Acme Corp", email="a@b.c"))
        add_client(entry)
        result = get_client("acme")
        assert result is not None
        assert result.address.name == "Acme Corp"

    def test_get_missing(self, tmp_config_dir: Path):
        assert get_client("nonexistent") is None

    def test_remove(self, tmp_config_dir: Path):
        entry = ClientEntry(id="acme", address=Address(name="Acme"))
        add_client(entry)
        assert remove_client("acme") is True
        assert get_client("acme") is None

    def test_remove_missing(self, tmp_config_dir: Path):
        assert remove_client("nope") is False

    def test_update_existing(self, tmp_config_dir: Path):
        entry = ClientEntry(id="acme", address=Address(name="Acme v1"))
        add_client(entry)
        updated = ClientEntry(id="acme", address=Address(name="Acme v2"))
        add_client(updated)
        result = get_client("acme")
        assert result.address.name == "Acme v2"


class TestInvoiceStorage:
    def _make_invoice(self, number: str) -> Invoice:
        return Invoice(
            invoice_number=number,
            date=date(2026, 4, 18),
            client=Address(name="Test"),
            items=[LineItem(description="Work", unit_price=100)],
        )

    def test_save_and_list(self, tmp_config_dir: Path):
        inv = self._make_invoice("INV-001")
        save_invoice(inv)
        invoices = list_invoices(2026)
        assert len(invoices) == 1
        assert invoices[0].invoice_number == "INV-001"

    def test_list_by_year(self, tmp_config_dir: Path):
        inv1 = Invoice(
            invoice_number="INV-2025",
            date=date(2025, 12, 1),
            client=Address(name="Test"),
            items=[LineItem(description="Work", unit_price=100)],
        )
        inv2 = self._make_invoice("INV-2026")
        save_invoice(inv1)
        save_invoice(inv2)
        assert len(list_invoices(2025)) == 1
        assert len(list_invoices(2026)) == 1
        assert len(list_invoices()) == 2

    def test_list_empty(self, tmp_config_dir: Path):
        assert list_invoices() == []

    def test_load_invoice_file_json(self, tmp_config_dir: Path, tmp_path: Path):
        data = {
            "invoice_number": "INV-FILE",
            "date": "2026-04-18",
            "client": {"name": "File Client"},
            "items": [{"description": "Work", "quantity": 1, "unit_price": 200}],
        }
        f = tmp_path / "inv.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        inv = load_invoice_file(f)
        assert inv.invoice_number == "INV-FILE"
        assert inv.total == 200.0

    def test_load_invoice_file_yaml(self, tmp_config_dir: Path, tmp_path: Path):
        import yaml

        data = {
            "invoice_number": "INV-YAML",
            "date": "2026-04-18",
            "client": {"name": "YAML Client"},
            "items": [{"description": "Work", "quantity": 2, "unit_price": 150}],
        }
        f = tmp_path / "inv.yaml"
        f.write_text(yaml.dump(data), encoding="utf-8")
        inv = load_invoice_file(f)
        assert inv.invoice_number == "INV-YAML"
        assert inv.total == 300.0

    def test_load_invoice_with_client_ref(self, tmp_config_dir: Path, tmp_path: Path):
        add_client(ClientEntry(id="acme", address=Address(name="Acme Corp", email="a@b.c")))
        data = {
            "invoice_number": "INV-REF",
            "date": "2026-04-18",
            "client": "acme",
            "client_id": "acme",
            "items": [{"description": "Work", "unit_price": 500}],
        }
        f = tmp_path / "inv_ref.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        inv = load_invoice_file(f)
        assert inv.client.name == "Acme Corp"
