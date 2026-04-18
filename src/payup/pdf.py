"""PDF invoice generation using fpdf2."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

from payup.locale import get_labels
from payup.models import Address, AppConfig, Invoice

FONT_CACHE_DIR = Path.home() / ".payup" / "fonts"
FONT_FILE = "NotoSansCJKsc-VF.ttf"


def _ensure_cjk_font() -> Path | None:
    """Check if CJK font is available. Returns font path or None."""
    font_path = FONT_CACHE_DIR / FONT_FILE
    if font_path.exists():
        return font_path
    return None


def _has_cjk_in_labels(labels: dict[str, str]) -> bool:
    """Check if any label contains CJK characters."""
    for text in labels.values():
        for ch in text:
            code = ord(ch)
            if (0x4E00 <= code <= 0x9FFF) or (0x3000 <= code <= 0x30FF):
                return True
    return False


class InvoicePDF(FPDF):
    """Custom PDF class with invoice layout."""

    def __init__(
        self,
        invoice: Invoice,
        config: AppConfig,
        labels: dict[str, str],
    ) -> None:
        super().__init__(unit="mm", format="A4")
        self.invoice = invoice
        self.config = config
        self.labels = labels
        self.accent = config.accent_color
        self._use_cjk = False
        self.set_auto_page_break(auto=True, margin=20)

    def _font(self, style: str = "", size: int = 12) -> None:
        """Set font, using CJK font if active."""
        family = "NotoSansCJK" if self._use_cjk else "Helvetica"
        self.set_font(family, style, size)

    def header(self) -> None:
        self._font("B", 28)
        self.set_text_color(*self.accent)
        self.cell(w=0, h=15, text=self.labels["invoice"], align="L")
        self._font("", 11)
        self.set_text_color(100, 100, 100)
        self.cell(w=0, h=15, text=self.invoice.invoice_number, align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*self.accent)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self) -> None:
        self.set_y(-15)
        self._font("I", 8)
        self.set_text_color(150, 150, 150)
        text = f"{self.labels['page']} {self.page_no()}/{{nb}}"
        self.cell(w=0, h=10, text=text, align="C")

    def build(self) -> None:
        """Build all invoice sections."""
        self.alias_nb_pages()

        # Try CJK font for non-Latin labels
        font_path = _ensure_cjk_font()
        if font_path and _has_cjk_in_labels(self.labels):
            try:
                self.add_font("NotoSansCJK", fname=str(font_path))
                self._use_cjk = True
            except Exception:
                self._use_cjk = False

        self.add_page()
        self._draw_meta()
        self._draw_addresses()
        self.ln(8)
        self._draw_items_table()
        self.ln(4)
        self._draw_totals()
        if self.invoice.notes:
            self.ln(6)
            self._draw_notes()
        self._draw_footer_message()

    def _draw_meta(self) -> None:
        self._font("", 10)
        self.set_text_color(80, 80, 80)

        x_date = 130
        y = self.get_y()

        self.set_xy(x_date, y)
        self._font("B", 9)
        self.cell(w=25, h=6, text=self.labels["date"] + ":", align="L")
        self._font("", 10)
        self.cell(w=0, h=6, text=self.invoice.date.isoformat(), new_x="LMARGIN", new_y="NEXT")

        self.set_xy(x_date, self.get_y())
        self._font("B", 9)
        self.cell(w=25, h=6, text=self.labels["due_date"] + ":", align="L")
        self._font("", 10)
        due = self.invoice.due_date.isoformat() if self.invoice.due_date else "N/A"
        self.cell(w=0, h=6, text=due, new_x="LMARGIN", new_y="NEXT")

        if self.invoice.po_number:
            self.set_xy(x_date, self.get_y())
            self._font("B", 9)
            self.cell(w=25, h=6, text=self.labels["po_number"] + ":", align="L")
            self._font("", 10)
            self.cell(w=0, h=6, text=self.invoice.po_number, new_x="LMARGIN", new_y="NEXT")

        if self.invoice.payment_terms:
            self.set_xy(x_date, self.get_y())
            self._font("B", 9)
            self.cell(w=25, h=6, text=self.labels["payment_terms"] + ":", align="L")
            self._font("", 10)
            self.cell(w=0, h=6, text=self.invoice.payment_terms, new_x="LMARGIN", new_y="NEXT")

        self.set_y(self.get_y() + 2)

    def _draw_addresses(self) -> None:
        sender = self.invoice.sender or self.config.sender
        if sender:
            self._draw_address_block(self.labels["from"], sender, x=10)
        self._draw_address_block(self.labels["bill_to"], self.invoice.client, x=110)

    def _draw_address_block(self, label: str, addr: Address, x: int) -> None:
        self.set_x(x)
        self._font("B", 9)
        self.set_text_color(*self.accent)
        self.cell(w=0, h=6, text=label, new_x="LMARGIN", new_y="NEXT")

        self.set_x(x)
        self._font("", 10)
        self.set_text_color(60, 60, 60)
        for line in addr.formatted():
            self.set_x(x)
            self.cell(w=0, h=5, text=line, new_x="LMARGIN", new_y="NEXT")

    def _draw_items_table(self) -> None:
        labels = self.labels
        col_widths = [90, 20, 35, 35]
        headers = [labels["description"], labels["quantity"], labels["unit_price"], labels["amount"]]

        self._font("B", 9)
        self.set_fill_color(*self.accent)
        self.set_text_color(255, 255, 255)
        for i, header in enumerate(headers):
            self.cell(w=col_widths[i], h=8, text=header, border=1, fill=True, align="C")
        self.ln()

        self._font("", 10)
        self.set_text_color(40, 40, 40)
        fill = False
        for item in self.invoice.items:
            if fill:
                self.set_fill_color(245, 245, 245)
            else:
                self.set_fill_color(255, 255, 255)
            self.cell(w=col_widths[0], h=7, text=item.description, border=1, fill=True)
            self.cell(w=col_widths[1], h=7, text=str(item.quantity), border=1, fill=True, align="C")
            self.cell(w=col_widths[2], h=7, text=self.invoice.format_amount(item.unit_price), border=1, fill=True, align="R")
            self.cell(w=col_widths[3], h=7, text=self.invoice.format_amount(item.amount), border=1, fill=True, align="R")
            self.ln()
            fill = not fill

    def _draw_totals(self) -> None:
        right_x = 145
        label_w = 35
        value_w = 35

        self.set_x(right_x)
        self._font("", 10)
        self.set_text_color(80, 80, 80)
        self.cell(w=label_w, h=7, text=self.labels["subtotal"] + ":", align="R")
        self.set_text_color(40, 40, 40)
        self.cell(w=value_w, h=7, text=self.invoice.format_amount(self.invoice.subtotal), align="R", new_x="LMARGIN", new_y="NEXT")

        if self.invoice.tax_rate > 0:
            self.set_x(right_x)
            self._font("", 10)
            self.set_text_color(80, 80, 80)
            tax_label = f"{self.labels['tax']} ({self.invoice.tax_rate * 100:.0f}%):"
            self.cell(w=label_w, h=7, text=tax_label, align="R")
            self.set_text_color(40, 40, 40)
            self.cell(w=value_w, h=7, text=self.invoice.format_amount(self.invoice.tax_amount), align="R", new_x="LMARGIN", new_y="NEXT")

        self.set_x(right_x)
        self.set_draw_color(*self.accent)
        self.set_line_width(0.5)
        self.line(right_x, self.get_y(), right_x + label_w + value_w, self.get_y())
        self.ln(2)

        self.set_x(right_x)
        self._font("B", 12)
        self.set_text_color(*self.accent)
        self.cell(w=label_w, h=9, text=self.labels["total"] + ":", align="R")
        self.cell(w=value_w, h=9, text=self.invoice.format_amount(self.invoice.total), align="R", new_x="LMARGIN", new_y="NEXT")

    def _draw_notes(self) -> None:
        self._font("B", 9)
        self.set_text_color(*self.accent)
        self.cell(w=0, h=6, text=self.labels["notes"], new_x="LMARGIN", new_y="NEXT")
        self._font("", 10)
        self.set_text_color(80, 80, 80)
        self.multi_cell(w=0, h=5, text=self.invoice.notes)

    def _draw_footer_message(self) -> None:
        self.ln(10)
        self._font("I", 10)
        self.set_text_color(*self.accent)
        self.cell(w=0, h=8, text=self.labels["thank_you"], align="C")


def generate_pdf(invoice: Invoice, config: AppConfig, output_path: Path) -> Path:
    """Generate an invoice PDF file. Returns the output path."""
    labels = get_labels(config.language)
    pdf = InvoicePDF(invoice, config, labels)
    pdf.build()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))
    return output_path
