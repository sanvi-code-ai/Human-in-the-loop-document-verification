
from backend.extract import extract_text_from_pdf

file_path = "backend/uploads/dummy_invoice_mismatch.pdf"

text = extract_text_from_pdf(r"C:\Users\SKT\Downloads\dummy_invoice_mismatch.pdf")

print(text)
