from types import SimpleNamespace
from decimal import Decimal

from backend.risk import calculate_risk, decide_invoice

reference = SimpleNamespace(
    amount=Decimal("50000.00")
)

uploaded = SimpleNamespace(
    amount=Decimal("55000.00")
)

mismatches = {"amount": True}

risk = calculate_risk(mismatches, reference, uploaded)

decision = decide_invoice(mismatches, risk["risk_score"])

print("Risk:", risk)
print("Decision:", decision)