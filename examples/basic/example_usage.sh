#!/usr/bin/env bash
# payup example: generate an invoice from JSON definition

# Initialize config (first time only)
payup init

# Add a client
payup client add acme --name "Acme Corp" --email "billing@acme.com" --line1 "1 Acme St" --city "New York" --state "NY" --zip "10001"

# Generate PDF invoice
payup generate --from example_invoice.json --output my-invoice.pdf

# List all invoices
payup list

# Show revenue total
payup total

# View config
payup config
