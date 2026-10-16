def calculate_risk(mismatches, reference_invoice, uploaded_invoice):
    risk_score = 0
    amount_difference = 0

    if "amount" in mismatches:
        reference_amount = float(reference_invoice.amount)
        uploaded_amount = float(uploaded_invoice.amount)

        if reference_amount > 0:
            amount_difference = (
                abs(uploaded_amount - reference_amount)
                / reference_amount
            ) * 100

            if amount_difference <= 1:
                risk_score += 10
            elif amount_difference <= 5:
                risk_score += 20
            else:
                risk_score += 30

    if "po_number" in mismatches:
        risk_score += 20

    if "invoice_number" in mismatches:
        risk_score += 15

    if "invoice_date" in mismatches:
        risk_score += 10

    if "due_date" in mismatches:
        risk_score += 5

    if "vendor" in mismatches:
        risk_score += 25

    if "currency" in mismatches:
        risk_score += 25

    risk_score = min(risk_score, 100)

    if risk_score < 20:
        risk_level = "LOW"
    elif risk_score < 50:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "amount_difference_percent": round(amount_difference, 2)
    }

def decide_invoice(mismatches, risk_score):
    if "vendor" in mismatches or "currency" in mismatches:
        return {
            "status": "REJECTED",
            "human_review_needed": False
        }

    if risk_score >= 50:
        return {
            "status": "HUMAN_REVIEW",
            "human_review_needed": True
        }

    if risk_score >= 20:
        important_fields = {
            "amount",
            "po_number",
            "invoice_number"
        }

        if important_fields.intersection(mismatches):
            return {
                "status": "HUMAN_REVIEW",
                "human_review_needed": True
            }

    return {
        "status": "AUTO_ACCEPTED",
        "human_review_needed": False
    }