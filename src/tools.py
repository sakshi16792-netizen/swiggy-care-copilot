
import re
import pandas as pd
import joblib

from src.features import build_features
from src.rag import retrieve
from src.predict import RISK_THRESHOLD

ORDERS_PATH = "data/processed/orders_clean.csv"
MODEL_PATH = "models/model_v2.pkl"


def get_order_details(order_id):
    """Return order details for a valid order ID."""
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):
        return {"error": "Invalid order ID. Expected format: ORD followed by 6 digits."}

    orders = pd.read_csv(ORDERS_PATH)
    match = orders[orders["order_id"] == order_id]

    if match.empty:
        return {"error": f"Order {order_id} was not found."}

    order = match.iloc[0]
    delay_min = max(
        0,
        int(order["actual_delivery_min"]) - int(order["promised_eta_min"])
    )

    return {
        "order_id": order_id,
        "city": order["city"],
        "payment_mode": order["payment_mode"],
        "promised_eta_min": int(order["promised_eta_min"]),
        "actual_delivery_min": int(order["actual_delivery_min"]),
        "delay_min": delay_min,
        "order_value_inr": float(order["order_value_inr"]),
        "membership_level": order["membership_level"]
    }


def check_delay_compensation(order_id):
    """Calculate late-delivery compensation using policy P01."""
    details = get_order_details(order_id)

    if "error" in details:
        return details

    delay = details["delay_min"]

    if delay >= 60:
        amount = 100
    elif delay >= 30:
        amount = 50
    else:
        amount = 0

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }


def predict_refund_risk(order_id):
    """Predict refund risk using the trained Part B model."""
    details = get_order_details(order_id)

    if "error" in details:
        return details

    orders = pd.read_csv(ORDERS_PATH)
    match = orders[orders["order_id"] == order_id]

    if match.empty:
        return {"error": f"Order {order_id} was not found."}

    order_dict = match.iloc[0].to_dict()

    # The Part B prediction function does not accept the target column.
    order_dict.pop("refund_requested", None)

    from src.predict import predict_one

    probability = predict_one(order_dict)

    return {
        "order_id": order_id,
        "risk_probability": probability,
        "is_high_risk": probability >= RISK_THRESHOLD
    }


def search_policy(query):
    """Retrieve the top three matching care policies."""
    results = retrieve(query, k=3)

    return {
        "query": query,
        "results": results
    }
