"""Multi-language label support for invoice PDFs."""

from __future__ import annotations

from typing import ClassVar

LABELS: ClassVar[dict[str, dict[str, str]]] = {
    "en": {
        "invoice": "INVOICE",
        "date": "Date",
        "due_date": "Due Date",
        "bill_to": "Bill To",
        "from": "From",
        "description": "Description",
        "quantity": "Qty",
        "unit_price": "Unit Price",
        "amount": "Amount",
        "subtotal": "Subtotal",
        "tax": "Tax",
        "total": "Total",
        "notes": "Notes",
        "thank_you": "Thank you for your business!",
        "payment_terms": "Payment Terms",
        "po_number": "PO Number",
        "page": "Page",
    },
    "ja": {
        "invoice": "請求書",
        "date": "日付",
        "due_date": "支払期限",
        "bill_to": "請求先",
        "from": "請求元",
        "description": "摘要",
        "quantity": "数量",
        "unit_price": "単価",
        "amount": "金額",
        "subtotal": "小計",
        "tax": "消費税",
        "total": "合計",
        "notes": "備考",
        "thank_you": "お取引きありがとうございます。",
        "payment_terms": "支払条件",
        "po_number": "注文番号",
        "page": "ページ",
    },
}


def get_labels(lang: str = "en") -> dict[str, str]:
    """Get label dictionary for a language."""
    if lang in LABELS:
        return LABELS[lang].copy()
    return LABELS["en"].copy()


def available_languages() -> list[str]:
    """Return list of available language codes."""
    return list(LABELS.keys())
