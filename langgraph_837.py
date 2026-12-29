import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TypedDict

import ollama
from langgraph.graph import StateGraph, START, END


# ==================================================
# 1. SHARED WORKFLOW STATE
# ==================================================

class ClaimState(TypedDict, total=False):
    claim: dict
    status: str
    validation_errors: list[str]
    edi_segments: list[str]
    acknowledgments: dict
    adjudication: dict
    payment: dict
    audit_log: list[str]
    ai_explanation: str


# ==================================================
# 2. CLAIM CREATION NODE
# ==================================================

def create_claim(state: ClaimState) -> dict:
    print("\n[1] Claim Creation Agent")

    claim = {
        "claim_id": "CLM1001",
        "member_id": "MEM1001",
        "patient_name": "Alex Sample",
        "provider_npi": "1234567893",
        "payer_id": "PAYER001",
        "diagnosis_code": "Z00.00",
        "procedure_code": "99213",
        "date_of_service": "2026-12-15",
        "billed_amount": 150.00
    }

    return {
        "claim": claim,
        "status": "CREATED",
        "audit_log": ["Synthetic claim created"]
    }


# ==================================================
# 3. VALIDATION NODE
# ==================================================

def validate_claim(state: ClaimState) -> dict:
    print("\n[2] Validation Agent")

    claim = state["claim"]
    errors = []

    if not claim.get("member_id"):
        errors.append("Missing member ID")

    npi = str(claim.get("provider_npi", ""))

    if not npi.isdigit() or len(npi) != 10:
        errors.append("Invalid provider NPI")

    if not claim.get("diagnosis_code"):
        errors.append("Missing diagnosis code")

    if not claim.get("procedure_code"):
        errors.append("Missing procedure code")

    try:
        date.fromisoformat(claim["date_of_service"])
    except (ValueError, KeyError):
        errors.append("Invalid date of service")

    if Decimal(str(claim.get("billed_amount", 0))) <= 0:
        errors.append("Billed amount must be positive")

    status = "VALIDATION_FAILED" if errors else "VALIDATED"

    return {
        "validation_errors": errors,
        "status": status,
        "audit_log": state["audit_log"] + [
            f"Validation result: {status}"
        ]
    }


def route_validation(state: ClaimState) -> str:
    if state["status"] == "VALIDATION_FAILED":
        return "explain"
    return "edi"


# ==================================================
# 4. EDI GENERATION NODE
# ==================================================

def generate_edi(state: ClaimState) -> dict:
    print("\n[3] EDI Generation Agent")

    claim = state["claim"]

    segments = [
        "ST*837*0001*005010X222A1~",
        f"CLM*{claim['claim_id']}*{claim['billed_amount']:.2f}***11:B:1*Y*A*Y*I~",
        f"HI*ABK:{claim['diagnosis_code']}~",
        "LX*1~",
        f"SV1*HC:{claim['procedure_code']}*{claim['billed_amount']:.2f}*UN*1***1~",
        f"DTP*472*D8*{claim['date_of_service'].replace('-', '')}~"
    ]

    return {
        "edi_segments": segments,
        "status": "EDI_PREPARED",
        "audit_log": state["audit_log"] + [
            "Illustrative EDI segments generated"
        ]
    }


# ==================================================
# 5. SUBMISSION NODE
# ==================================================

def submit_claim(state: ClaimState) -> dict:
    print("\n[4] Submission Agent")

    return {
        "status": "SUBMITTED_SIMULATED",
        "audit_log": state["audit_log"] + [
            "Synthetic claim submitted to simulated clearinghouse"
        ]
    }


# ==================================================
# 6. ACKNOWLEDGMENT NODE
# ==================================================

def process_acknowledgments(state: ClaimState) -> dict:
    print("\n[5] Acknowledgment Agent")

    # Synthetic responses for demonstration.
    acknowledgments = {
        "999": "ACCEPTED",
        "277CA": "ACCEPTED"
    }

    return {
        "acknowledgments": acknowledgments,
        "status": "ACCEPTED_FOR_PROCESSING",
        "audit_log": state["audit_log"] + [
            "Synthetic 999 and 277CA accepted"
        ]
    }


def route_acknowledgment(state: ClaimState) -> str:
    ack = state["acknowledgments"]

    if ack.get("999") != "ACCEPTED":
        return "explain"

    if ack.get("277CA") != "ACCEPTED":
        return "explain"

    return "adjudicate"


# ==================================================
# 7. ADJUDICATION NODE
# ==================================================

def adjudicate_claim(state: ClaimState) -> dict:
    print("\n[6] Adjudication Agent")

    billed = Decimal(str(state["claim"]["billed_amount"]))
    allowed = billed * Decimal("0.80")
    adjustment = billed - allowed
    patient = Decimal("20.00")
    paid = max(Decimal("0.00"), allowed - patient)

    adjudication = {
        "billed": float(billed),
        "allowed": float(allowed),
        "adjustment": float(adjustment),
        "patient_responsibility": float(patient),
        "payer_paid": float(paid)
    }

    return {
        "adjudication": adjudication,
        "status": "ADJUDICATED",
        "audit_log": state["audit_log"] + [
            "Synthetic adjudication completed"
        ]
    }


# ==================================================
# 8. PAYMENT NODE
# ==================================================

def generate_payment(state: ClaimState) -> dict:
    print("\n[7] Payment Agent")

    payment = {
        "transaction": "835_SIMULATED",
        "claim_id": state["claim"]["claim_id"],
        "amount": state["adjudication"]["payer_paid"],
        "status": "PAID_SIMULATED"
    }

    return {
        "payment": payment,
        "status": "COMPLETED",
        "audit_log": state["audit_log"] + [
            "Synthetic payment result generated"
        ]
    }


# ==================================================
# 9. AI EXPLANATION NODE
# ==================================================

def explain_result(state: ClaimState) -> dict:
    print("\n[8] AI Explanation Agent")

    summary = {
        "claim": state.get("claim", {}),
        "status": state.get("status"),
        "validation_errors": state.get("validation_errors", []),
        "acknowledgments": state.get("acknowledgments", {}),
        "adjudication": state.get("adjudication", {}),
        "payment": state.get("payment", {})
    }

    try:
        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Explain synthetic healthcare claim workflows "
                        "using only the supplied JSON. "
                        "Do not invent payer rules or actual payments."
                    )
                },
                {
                    "role": "user",
                    "content": json.dumps(summary, indent=2)
                }
            ]
        )

        explanation = response["message"]["content"]

    except Exception as error:
        explanation = f"AI explanation unavailable: {error}"

    return {
        "ai_explanation": explanation,
        "audit_log": state["audit_log"] + [
            "AI explanation stage completed"
        ]
    }


# ==================================================
# 10. BUILD LANGGRAPH
# ==================================================

workflow = StateGraph(ClaimState)

workflow.add_node("create", create_claim)
workflow.add_node("validate", validate_claim)
workflow.add_node("edi", generate_edi)
workflow.add_node("submit", submit_claim)
workflow.add_node("acknowledge", process_acknowledgments)
workflow.add_node("adjudicate", adjudicate_claim)
workflow.add_node("payment", generate_payment)
workflow.add_node("explain", explain_result)

workflow.add_edge(START, "create")
workflow.add_edge("create", "validate")

workflow.add_conditional_edges(
    "validate",
    route_validation,
    {
        "edi": "edi",
        "explain": "explain"
    }
)

workflow.add_edge("edi", "submit")
workflow.add_edge("submit", "acknowledge")

workflow.add_conditional_edges(
    "acknowledge",
    route_acknowledgment,
    {
        "adjudicate": "adjudicate",
        "explain": "explain"
    }
)

workflow.add_edge("adjudicate", "payment")
workflow.add_edge("payment", "explain")
workflow.add_edge("explain", END)

app = workflow.compile()


# ==================================================
# 11. EXECUTE WORKFLOW
# ==================================================

if __name__ == "__main__":
    final_state = app.invoke({})

    output_file = (
        Path(__file__).resolve().parent
        / "langgraph_837_result.json"
    )

    output_file.write_text(
        json.dumps(final_state, indent=2),
        encoding="utf-8"
    )

    print("\nFINAL STATUS:", final_state["status"])
    print("\nAI EXPLANATION:")
    print(final_state.get("ai_explanation", ""))

    print("\nAUDIT LOG:")
    for entry in final_state["audit_log"]:
        print("-", entry)

    print("\nResults saved to:", output_file)