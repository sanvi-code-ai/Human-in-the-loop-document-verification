from backend.database import SessionLocal
from backend.models import UploadedInvoice
from backend.verification import verify_invoice_with_risk

db = SessionLocal()

try:
    invoice = db.query(UploadedInvoice).first()

    if invoice is None:
        print("No uploaded invoice found")
    else:
        result = verify_invoice_with_risk(db, invoice.id)
        print(result)

finally:
    db.close()

