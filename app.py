
import os
import sys
import uuid
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Ensure project imports and relative data paths work
PROJECT_DIR = Path(__file__).resolve().parent
os.chdir(PROJECT_DIR)

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

app = FastAPI(
    title="Swiggy Care Copilot API",
    description="API for refund-risk prediction and customer-care assistance",
    version="1.0.0"
)

# Keep conversation memory for each active session
SESSIONS = {}


class PredictRiskRequest(BaseModel):
    order_id: str = Field(..., min_length=1)


class TriageRequest(BaseModel):
    message: str = Field(..., min_length=1)


class AskRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str | None = None


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Swiggy Care Copilot API"
    }


@app.post("/predict-risk")
def predict_risk(request: PredictRiskRequest):
    from src.predict import predict_one, RISK_THRESHOLD

    orders_path = PROJECT_DIR / "data" / "processed" / "orders_clean.csv"

    if not orders_path.exists():
        raise HTTPException(
            status_code=500,
            detail="Processed orders data file was not found."
        )

    orders = pd.read_csv(orders_path)

    matching_orders = orders[
        orders["order_id"].astype(str) == request.order_id
    ]

    if matching_orders.empty:
        raise HTTPException(
            status_code=404,
            detail="Order ID was not found."
        )

    order = matching_orders.iloc[0].to_dict()

    # Remove the actual outcome before making a prediction
    order.pop("refund_requested", None)

    try:
        probability = float(predict_one(order))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Risk prediction could not be completed."
        )

    return {
        "order_id": request.order_id,
        "refund_risk_probability": probability,
        "risk_flag": probability >= RISK_THRESHOLD,
        "risk_threshold": RISK_THRESHOLD
    }


@app.post("/triage")
def triage(request: TriageRequest):
    from src.ticket_classifier import classify_ticket

    try:
        result = classify_ticket(request.message)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ticket classification could not be completed."
        )

    return {
        "message": request.message,
        "category": result["category"],
        "confidence": result["confidence"]
    }


@app.post("/ask")
def ask(request: AskRequest):
    from src.agent import run_agent
    from src.memory import Memory

    # Create a new session when no session ID is supplied
    session_id = request.session_id or str(uuid.uuid4())

    # Reuse memory when the session already exists
    if session_id not in SESSIONS:
        SESSIONS[session_id] = Memory()

    try:
        result = run_agent(
            request.message,
            session=SESSIONS[session_id]
        )

        # Keep the updated session memory
        SESSIONS[session_id] = result["session"]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="The customer-care agent could not process the request."
        )

    return {
        "session_id": session_id,
        "answer": result["answer"],
        "trace": result["trace"],
        "tools_called": result["tools_called"]
    }
