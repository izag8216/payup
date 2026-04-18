"""Data models for invoices, clients, and line items."""

from __future__ import annotations

from datetime import date as date_type
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class Address(BaseModel):
    """Mailing address."""

    name: str
    line1: str = ""
    line2: str = ""
    city: str = ""
    state: str = ""
    zip_code: str = ""
    country: str = ""
    email: str = ""
    phone: str = ""

    def formatted(self) -> list[str]:
        """Return address lines for PDF rendering."""
        lines = [self.name]
        if self.line1:
            lines.append(self.line1)
        if self.line2:
            lines.append(self.line2)
        city_state = ", ".join(p for p in [self.city, self.state] if p)
        if city_state and self.zip_code:
            lines.append(f"{city_state} {self.zip_code}")
        elif city_state:
            lines.append(city_state)
        elif self.zip_code:
            lines.append(self.zip_code)
        if self.country:
            lines.append(self.country)
        if self.email:
            lines.append(self.email)
        if self.phone:
            lines.append(self.phone)
        return lines


class LineItem(BaseModel):
    """A single line item on an invoice."""

    description: str
    quantity: float = 1.0
    unit_price: float

    @field_validator("quantity")
    @classmethod
    def quantity_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Quantity must be positive")
        return v

    @field_validator("unit_price")
    @classmethod
    def unit_price_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Unit price cannot be negative")
        return v

    @property
    def amount(self) -> float:
        return round(self.quantity * self.unit_price, 2)


class Invoice(BaseModel):
    """Complete invoice data."""

    invoice_number: str
    date: date_type = Field(default_factory=date_type.today)
    due_date: Optional[date_type] = None
    client: Address
    sender: Optional[Address] = None
    items: list[LineItem] = Field(min_length=1)
    currency: str = "USD"
    currency_symbol: str = "$"
    symbol_prefix: bool = True
    tax_rate: float = 0.0
    notes: str = ""
    payment_terms: str = ""
    po_number: str = ""

    @field_validator("tax_rate")
    @classmethod
    def tax_rate_range(cls, v: float) -> float:
        if v < 0 or v > 1:
            raise ValueError("Tax rate must be between 0 and 1 (e.g. 0.10 for 10%)")
        return v

    @model_validator(mode="after")
    def set_due_date_default(self) -> Invoice:
        if self.due_date is None:
            from datetime import timedelta

            object.__setattr__(self, "due_date", self.date + timedelta(days=30))
        return self

    @property
    def subtotal(self) -> float:
        return round(sum(item.amount for item in self.items), 2)

    @property
    def tax_amount(self) -> float:
        return round(self.subtotal * self.tax_rate, 2)

    @property
    def total(self) -> float:
        return round(self.subtotal + self.tax_amount, 2)

    def format_amount(self, amount: float) -> str:
        """Format a monetary amount with currency symbol."""
        formatted = f"{amount:,.2f}"
        if self.symbol_prefix:
            return f"{self.currency_symbol}{formatted}"
        return f"{formatted}{self.currency_symbol}"


class ClientEntry(BaseModel):
    """Stored client for reuse."""

    id: str
    address: Address
    default_currency: str = "USD"
    default_currency_symbol: str = "$"
    default_symbol_prefix: bool = True
    default_tax_rate: float = 0.0
    default_payment_terms: str = ""


class AppConfig(BaseModel):
    """Application configuration."""

    sender: Optional[Address] = None
    currency: str = "USD"
    currency_symbol: str = "$"
    symbol_prefix: bool = True
    tax_rate: float = 0.0
    language: str = "en"
    payment_terms: str = "Net 30"
    accent_color: tuple[int, int, int] = (41, 128, 185)
    logo_path: Optional[str] = None
    next_invoice_number: int = 1
    invoice_prefix: str = "INV"
