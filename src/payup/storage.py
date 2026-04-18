"""File storage for invoices and clients."""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Optional

import yaml

from payup.config import ensure_dir
from payup.models import Address, ClientEntry, Invoice

CLIENTS_FILE = Path.home() / ".payup" / "clients.json"
INVOICES_DIR = Path.home() / ".payup" / "invoices"


def _ensure_invoices_dir() -> Path:
    INVOICES_DIR.mkdir(parents=True, exist_ok=True)
    return INVOICES_DIR


# --- Client storage ---


def load_clients() -> dict[str, ClientEntry]:
    """Load all clients from disk."""
    if not CLIENTS_FILE.exists():
        return {}
    data = json.loads(CLIENTS_FILE.read_text(encoding="utf-8"))
    return {k: ClientEntry(**v) for k, v in data.items()}


def save_clients(clients: dict[str, ClientEntry]) -> None:
    """Save all clients to disk."""
    ensure_dir()
    data = {k: v.model_dump() for k, v in clients.items()}
    CLIENTS_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )


def add_client(entry: ClientEntry) -> None:
    """Add or update a client."""
    clients = load_clients()
    clients[entry.id] = entry
    save_clients(clients)


def remove_client(client_id: str) -> bool:
    """Remove a client. Returns True if found and removed."""
    clients = load_clients()
    if client_id not in clients:
        return False
    del clients[client_id]
    save_clients(clients)
    return True


def get_client(client_id: str) -> Optional[ClientEntry]:
    """Get a single client by ID."""
    clients = load_clients()
    return clients.get(client_id)


# --- Invoice storage ---


def save_invoice(invoice: Invoice) -> Path:
    """Save invoice data as JSON. Returns the file path."""
    _ensure_invoices_dir()
    year = invoice.date.year
    filename = f"{invoice.invoice_number}.json"
    filepath = INVOICES_DIR / str(year) / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    data = invoice.model_dump(mode="json")
    filepath.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    return filepath


def load_invoice(invoice_number: str, year: Optional[int] = None) -> Optional[Invoice]:
    """Load a single invoice by number."""
    if year:
        filepath = INVOICES_DIR / str(year) / f"{invoice_number}.json"
        if filepath.exists():
            data = json.loads(filepath.read_text(encoding="utf-8"))
            return _parse_invoice(data)
    else:
        for year_dir in sorted(INVOICES_DIR.iterdir(), reverse=True):
            if not year_dir.is_dir():
                continue
            filepath = year_dir / f"{invoice_number}.json"
            if filepath.exists():
                data = json.loads(filepath.read_text(encoding="utf-8"))
                return _parse_invoice(data)
    return None


def list_invoices(year: Optional[int] = None) -> list[Invoice]:
    """List all invoices, optionally filtered by year."""
    invoices: list[Invoice] = []
    if not INVOICES_DIR.exists():
        return invoices

    dirs = [INVOICES_DIR / str(year)] if year else sorted(INVOICES_DIR.iterdir())
    for d in dirs:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                invoices.append(_parse_invoice(data))
            except Exception:
                continue
    return invoices


def load_invoice_file(filepath: Path) -> Invoice:
    """Load invoice from a JSON or YAML file."""
    text = filepath.read_text(encoding="utf-8")
    if filepath.suffix in (".yml", ".yaml"):
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)

    client_id = data.pop("client_id", None)
    if client_id and isinstance(data.get("client"), str):
        client_entry = get_client(client_id)
        if client_entry:
            data["client"] = client_entry.address.model_dump()

    if isinstance(data.get("date"), str):
        data["date"] = date.fromisoformat(data["date"])
    if isinstance(data.get("due_date"), str):
        data["due_date"] = date.fromisoformat(data["due_date"])
    elif data.get("due_date") is None:
        data.pop("due_date", None)

    return Invoice(**data)


def _parse_invoice(data: dict) -> Invoice:
    """Parse invoice data, converting date strings."""
    if isinstance(data.get("date"), str):
        data["date"] = date.fromisoformat(data["date"])
    if isinstance(data.get("due_date"), str):
        data["due_date"] = date.fromisoformat(data["due_date"])
    return Invoice(**data)
