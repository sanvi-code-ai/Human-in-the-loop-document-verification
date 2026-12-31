from backend.risk import calculate_risk, decide_invoice
from backend.models import RefernceInvoices, UploadedInvoice, VerificationResult

def compare_invoices(reference_invoice, uploaded_invoice):
    mismatches = {}

    if reference_invoice.invoice_number != uploaded_invoice.invoice_number:
        mismatches["invoice_number"] = True

    if reference_invoice.vendor != uploaded_invoice.vendor:
        mismatches["vendor"] = True

    if reference_invoice.po_number != uploaded_invoice.po_number:
        mismatches["po_number"] = True

    if reference_invoice.invoice_date != uploaded_invoice.invoice_date:
        mismatches["invoice_date"] = True

    if reference_invoice.due_date != uploaded_invoice.due_date:
        mismatches["due_date"] = True

    if reference_invoice.amount != uploaded_invoice.amount:
        mismatches["amount"] = True

    if reference_invoice.currency != uploaded_invoice.currency:
        mismatches["currency"] = True

    return mismatches



def verify_invoice(db, uploaded_invoice_id):
    uploaded_invoice = db.query(UploadedInvoice).filter(
        UploadedInvoice.id == uploaded_invoice_id
    ).first()


    if not uploaded_invoice:
        return {"error": "Uploaded invoice not found"}

    reference_invoice = db.query(RefernceInvoices).filter(
        RefernceInvoices.invoice_number == uploaded_invoice.invoice_number
    ).first()

    if not reference_invoice:
        return {"error": "Reference invoice not found"}

    mismatches = compare_invoices(reference_invoice, uploaded_invoice)

    return mismatches

def verify_invoice_with_risk(db, uploaded_invoice_id):
    uploaded_invoice = db.query(UploadedInvoice).filter(
        UploadedInvoice.id == uploaded_invoice_id
    ).first()

    if not uploaded_invoice:
        return {"error": "Uploaded invoice not found"}

    reference_invoice = db.query(RefernceInvoices).filter(
        RefernceInvoices.invoice_number == uploaded_invoice.invoice_number
    ).first()

    if not reference_invoice:
        return {"error": "Reference invoice not found"}

    mismatches = compare_invoices(reference_invoice, uploaded_invoice)

    risk = calculate_risk(
        mismatches,
        reference_invoice,
        uploaded_invoice
    )

    decision = decide_invoice(
        mismatches,
        risk["risk_score"]
    )

     
    result = VerificationResult(
        uploaded_invoice_id=uploaded_invoice.id,
        risk_score=risk["risk_score"],
        risk_level=risk["risk_level"],
        human_review_needed=decision["human_review_needed"],
        status=decision["status"]
    )

    db.add(result)
    db.commit()
    db.refresh(result)

    return {
        "verification_result_id": result.id,
        "uploaded_invoice_id": uploaded_invoice.id,
        "mismatches": mismatches,
        **risk,
        **decision
    }

def review_invoice(db, uploaded_invoice_id, reviewer_decision, reviewer_comment):

    result = db.query(VerificationResult).filter(
        VerificationResult.uploaded_invoice_id == uploaded_invoice_id
    ).order_by(
        VerificationResult.id.desc()
    ).first()

    if not result:
        return {"error": "Verification result not found"}

    if not result.human_review_needed:
        return {"error": "Invoice is not pending human review"}

    if reviewer_decision not in ["APPROVED", "REJECTED"]:
        return {"error": "Invalid review decision"}

    result.status = reviewer_decision
    result.human_review_needed = False
    result.reviewer_comment = reviewer_comment

    db.commit()
    db.refresh(result)

    return {
        "uploaded_invoice_id": uploaded_invoice_id,
        "reviewer_decision": reviewer_decision,
        "reviewer_comment": reviewer_comment,
        "status": result.status,
        "human_review_needed": result.human_review_needed
    }
