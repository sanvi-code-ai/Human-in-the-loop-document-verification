from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database import Base, engine, SessionLocal
from backend import models
from backend.extract import extract_text_from_pdf
from backend.parser import parse_invoice_text
from backend.verification import verify_invoice_with_risk, review_invoice
from pathlib import Path
from uuid import uuid4

app = FastAPI()

Base.metadata.create_all(bind=engine)  #tells SQLAlchemy to create the tables defined in models


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "HITL Document Verification API is running"}

@app.post("/invoices/{uploaded_invoice_id}/verify")
def verify_invoice_endpoint(
    uploaded_invoice_id: int ,
    db: Session = Depends(get_db)
):
    result = verify_invoice_with_risk(db, uploaded_invoice_id)

    if "error" in result:
        raise HTTPException(status_code = 404, detail=result["error"])

    return result


UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@app.post("/invoices/upload")
async def upload_invoice(file: UploadFile = File(...),db: Session = Depends(get_db)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read()

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 10 MB"
        )

    unique_filename = f"{uuid4().hex}.pdf"

    file_path = UPLOAD_DIR / unique_filename
    file_path.write_bytes(contents)
    extracted_text = extract_text_from_pdf(file_path)
    invoice_data = parse_invoice_text(extracted_text)
    uploaded_invoice = models.UploadedInvoice(**invoice_data)
    db.add(uploaded_invoice)
    db.commit()
    db.refresh(uploaded_invoice)

    return {
    "message": "Invoice uploaded and processed successfully",
    "filename": unique_filename,
    "file_size": len(contents),
    "uploaded_invoice_id": uploaded_invoice.id,
    "extracted_data": invoice_data
}

@app.get("/invoices/pending-review")
def get_pending_review_invoices(
    db: Session = Depends(get_db)
):
    latest_results = db.query(
        func.max(models.VerificationResult.id).label("latest_id")
    ).group_by(
        models.VerificationResult.uploaded_invoice_id
    ).subquery()

    results = db.query(models.VerificationResult).join(
        latest_results,
        models.VerificationResult.id == latest_results.c.latest_id
    ).filter(
        models.VerificationResult.human_review_needed == True
    ).all()

    pending_invoices = []

    for result in results:
        invoice = db.query(models.UploadedInvoice).filter(
            models.UploadedInvoice.id == result.uploaded_invoice_id
        ).first()

        if invoice:
            pending_invoices.append({
                "verification_result_id": result.id,
                "uploaded_invoice_id": invoice.id,
                "invoice_number": invoice.invoice_number,
                "vendor": invoice.vendor,
                "amount": float(invoice.amount),
                "risk_score": result.risk_score,
                "risk_level": result.risk_level,
                "status": result.status
            })

    return pending_invoices

@app.post("/invoices/{uploaded_invoice_id}/review")
def review_invoice_endpoint(
    uploaded_invoice_id: int,
    reviewer_decision: str,
    reviewer_comment: str,
    db: Session = Depends(get_db)
):
    result = review_invoice(
        db,
        uploaded_invoice_id,
        reviewer_decision,
        reviewer_comment
    )

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result