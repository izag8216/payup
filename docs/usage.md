# Usage Guide

## Configuration

### Initial Setup

```bash
payup init
```

This creates `~/.payup/config.yml` with sample settings. Edit it to match your business.

### Config Fields

| Field | Description | Default |
|-------|-------------|---------|
| `sender` | Your business address | - |
| `currency` | Default currency code | USD |
| `currency_symbol` | Currency symbol | $ |
| `symbol_prefix` | Symbol before amount | true |
| `language` | Invoice labels language | en |
| `tax_rate` | Default tax rate (0-1) | 0.0 |
| `payment_terms` | Default payment terms | Net 30 |
| `accent_color` | RGB tuple for PDF styling | (41, 128, 185) |
| `invoice_prefix` | Prefix for auto-numbering | INV |

## Client Management

### Add a Client

```bash
payup client add acme \
  --name "Acme Corporation" \
  --email "billing@acme.com" \
  --line1 "100 Business Park" \
  --city "San Francisco" \
  --state "CA" \
  --zip "94105" \
  --country "USA"
```

### Reference Client in Invoice

In your invoice JSON, use the client ID instead of a full address:

```json
{
  "client": "acme",
  "client_id": "acme",
  "invoice_number": "INV-0042",
  "items": [{"description": "Service", "unit_price": 5000}]
}
```

## Invoice Generation

### Basic Invoice (JSON)

```json
{
  "invoice_number": "INV-0001",
  "date": "2026-04-18",
  "client": {
    "name": "Client Name",
    "email": "client@example.com"
  },
  "items": [
    {"description": "Development work", "quantity": 10, "unit_price": 150},
    {"description": "Code review", "quantity": 2, "unit_price": 100}
  ],
  "tax_rate": 0.10,
  "notes": "Payment via bank transfer."
}
```

### Generate

```bash
payup generate --from invoice.json
payup generate --from invoice.yaml      # YAML also supported
payup generate --from inv.json -o out.pdf  # Custom output path
payup generate --from inv.json --lang ja   # Japanese labels
```

### Invoice with YAML

```yaml
invoice_number: INV-0002
date: "2026-04-18"
client:
  name: Client Corp
  email: billing@client.com
items:
  - description: Consulting
    quantity: 8
    unit_price: 200
tax_rate: 0.10
notes: Thank you for your business.
payment_terms: Net 15
```

## Currency Configuration

### JPY (symbol after amount)

```json
{
  "currency": "JPY",
  "currency_symbol": "¥",
  "symbol_prefix": false
}
```

### EUR

```json
{
  "currency": "EUR",
  "currency_symbol": "€",
  "symbol_prefix": true
}
```

## Revenue Reports

```bash
payup list                    # All invoices
payup list --year 2026        # Filter by year
payup list --format json      # JSON output
payup total                   # Revenue across all years
payup total --year 2026       # Revenue for 2026
```

## File Locations

| Path | Content |
|------|---------|
| `~/.payup/config.yml` | Configuration |
| `~/.payup/clients.json` | Client master data |
| `~/.payup/invoices/{year}/` | Saved invoice data |
| `~/.payup/fonts/` | Optional CJK fonts |
