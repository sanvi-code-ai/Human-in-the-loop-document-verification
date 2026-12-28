
from backend.extract import extract_text_from_pdf
from backend.parser import parse_invoice_text

file_path = r"backend/uploads/dummy_invoice.pdf"

text = extract_text_from_pdf(file_path)

invoice_data = parse_invoice_text(text)

print(invoice_data)
