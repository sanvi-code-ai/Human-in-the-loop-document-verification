
import re
from datetime import datetime

def parse_invoice_text(text):
    patterns = {
        "invoice_number": r"Invoice Number:\s*(.+)",
        "vendor": r"Vendor:\s*(.+)",
        "po_number": r"PO Number:\s*(.+)",
        "invoice_date": r"Invoice Date:\s*(\d{4}-\d{2}-\d{2})",
        "due_date": r"Due Date:\s*(\d{4}-\d{2}-\d{2})",
        "amount": r"Amount:\s*([\d,.]+)",
        "currency": r"Currency:\s*([A-Z]{3})"
    }

    invoice_data = {}

    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            invoice_data[field] = match.group(1).strip()
        else:
            invoice_data[field] = None

    if invoice_data["invoice_date"]:
        invoice_data["invoice_date"] = datetime.strptime(
            invoice_data["invoice_date"], "%Y-%m-%d"
        ).date()

    if invoice_data["due_date"]:
        invoice_data["due_date"] = datetime.strptime(
            invoice_data["due_date"], "%Y-%m-%d"
        ).date()

    if invoice_data["amount"]:
        invoice_data["amount"] = float(
            invoice_data["amount"].replace(",", "")
        )

    return invoice_data
