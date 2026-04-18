"""CLI interface for payup."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import click

from payup import __version__
from payup.config import ensure_dir, load_config, sample_config, save_config
from payup.locale import available_languages
from payup.models import Address, AppConfig, ClientEntry, Invoice, LineItem
from payup.pdf import generate_pdf
from payup.storage import (
    add_client,
    get_client,
    list_invoices,
    load_invoice_file,
    remove_client,
    save_invoice,
)


@click.group()
@click.version_option(version=__version__, prog_name="payup")
def main() -> None:
    """payup -- Simple offline invoice generator. JSON/YAML to professional PDF."""
    pass


@main.command()
@click.option("--force", is_flag=True, help="Overwrite existing config.")
def init(force: bool) -> None:
    """Initialize payup config directory with sample files."""
    config_dir = ensure_dir()
    config_file = config_dir / "config.yml"

    if config_file.exists() and not force:
        click.echo(f"Config already exists at {config_file}")
        click.echo("Use --force to overwrite.")
        return

    sample = sample_config()
    config_file.write_text(sample, encoding="utf-8")
    click.echo(f"Created config at {config_file}")
    click.echo("Edit it with your business details, then run 'payup generate'.")


@main.command()
@click.option("--from", "from_file", required=True, type=click.Path(exists=True), help="Invoice JSON/YAML file.")
@click.option("--output", "-o", type=click.Path(), default=None, help="Output PDF path (default: ./<invoice_number>.pdf).")
@click.option("--lang", type=click.Choice(available_languages()), default=None, help="Invoice language.")
def generate(from_file: str, output: str | None, lang: str | None) -> None:
    """Generate a PDF invoice from a JSON or YAML file."""
    config = load_config()
    if lang:
        config.language = lang

    try:
        invoice = load_invoice_file(Path(from_file))
    except Exception as e:
        click.echo(f"Error loading invoice: {e}", err=True)
        sys.exit(1)

    if not invoice.sender and config.sender:
        invoice = Invoice(
            **{**invoice.model_dump(), "sender": config.sender.model_dump()}
        )

    if invoice.sender is None:
        invoice = Invoice(
            **{**invoice.model_dump(), "sender": Address(name="(Sender not set)").model_dump()}
        )

    out_path = Path(output) if output else Path(f"{invoice.invoice_number}.pdf")

    try:
        result = generate_pdf(invoice, config, out_path)
        save_invoice(invoice)
        click.echo(f"Invoice generated: {result}")
        click.echo(f"  {invoice.invoice_number}: {invoice.format_amount(invoice.total)}")
    except Exception as e:
        click.echo(f"Error generating PDF: {e}", err=True)
        sys.exit(1)


@main.command("list")
@click.option("--year", type=int, default=None, help="Filter by year.")
@click.option("--format", "fmt", type=click.Choice(["table", "json"]), default="table")
def list_cmd(year: int | None, fmt: str) -> None:
    """List saved invoices."""
    invoices = list_invoices(year)
    if not invoices:
        click.echo("No invoices found.")
        return

    if fmt == "json":
        data = [
            {
                "number": inv.invoice_number,
                "date": inv.date.isoformat(),
                "client": inv.client.name,
                "total": inv.total,
                "currency": inv.currency,
            }
            for inv in invoices
        ]
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return

    click.echo(f"{'Number':<15} {'Date':<12} {'Client':<25} {'Total':>15}")
    click.echo("-" * 70)
    for inv in invoices:
        click.echo(
            f"{inv.invoice_number:<15} {inv.date.isoformat():<12} {inv.client.name:<25} {inv.format_amount(inv.total):>15}"
        )


@main.command()
@click.option("--year", type=int, default=None, help="Filter by year.")
def total(year: int | None) -> None:
    """Show revenue summary."""
    invoices = list_invoices(year)
    if not invoices:
        click.echo("No invoices found.")
        return

    by_currency: dict[str, list[Invoice]] = {}
    for inv in invoices:
        by_currency.setdefault(inv.currency, []).append(inv)

    for currency, invs in by_currency.items():
        grand = sum(inv.total for inv in invs)
        sample = invs[0]
        click.echo(f"{currency}: {sample.format_amount(grand)} ({len(invs)} invoices)")


@main.group()
def client() -> None:
    """Manage client contacts."""
    pass


@client.command("add")
@click.argument("client_id")
@click.option("--name", required=True, help="Client name.")
@click.option("--email", default="", help="Email address.")
@click.option("--line1", default="", help="Address line 1.")
@click.option("--city", default="", help="City.")
@click.option("--state", default="", help="State/Province.")
@click.option("--zip", "zip_code", default="", help="ZIP/Postal code.")
@click.option("--country", default="", help="Country.")
def client_add(
    client_id: str,
    name: str,
    email: str,
    line1: str,
    city: str,
    state: str,
    zip_code: str,
    country: str,
) -> None:
    """Add a new client."""
    entry = ClientEntry(
        id=client_id,
        address=Address(
            name=name,
            email=email,
            line1=line1,
            city=city,
            state=state,
            zip_code=zip_code,
            country=country,
        ),
    )
    add_client(entry)
    click.echo(f"Client '{client_id}' added.")


@client.command("list")
def client_list() -> None:
    """List all clients."""
    from payup.storage import load_clients

    clients = load_clients()
    if not clients:
        click.echo("No clients found.")
        return
    for cid, entry in clients.items():
        click.echo(f"  {cid}: {entry.address.name} <{entry.address.email}>")


@client.command("remove")
@click.argument("client_id")
def client_remove(client_id: str) -> None:
    """Remove a client."""
    if remove_client(client_id):
        click.echo(f"Client '{client_id}' removed.")
    else:
        click.echo(f"Client '{client_id}' not found.", err=True)
        sys.exit(1)


@main.command()
def config() -> None:
    """Show current configuration."""
    cfg = load_config()
    click.echo(f"Config directory: {ensure_dir()}")
    click.echo(f"Currency: {cfg.currency} ({cfg.currency_symbol})")
    click.echo(f"Language: {cfg.language}")
    click.echo(f"Tax rate: {cfg.tax_rate * 100:.0f}%")
    click.echo(f"Payment terms: {cfg.payment_terms}")
    click.echo(f"Accent color: rgb{cfg.accent_color}")
    click.echo(f"Next invoice #: {cfg.invoice_prefix}-{cfg.next_invoice_number:04d}")
    if cfg.sender:
        click.echo(f"Sender: {cfg.sender.name}")
    else:
        click.echo("Sender: (not configured)")
