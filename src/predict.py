RISK_THRESHOLD = 0.2


import joblib
from pathlib import Path

def load_model(version):
    if version not in ["v1", "v2"]:
        raise ValueError("Version must be 'v1' or 'v2'.")

    model_path = f"models/model_{version}.pkl"
    artifact = joblib.load(model_path)

    return artifact


import pandas as pd
from src.features import build_features

_MODEL_CACHE = {}
_CUSTOMER_SEGMENTS = None

def predict_one(order_dict):
    global _CUSTOMER_SEGMENTS

    if not isinstance(order_dict, dict):
        raise TypeError("order_dict must be a dictionary.")

    if "refund_requested" in order_dict:
        raise ValueError("Input must not contain refund_requested.")

    if "customer_id" not in order_dict:
        raise ValueError("customer_id is required.")

    # Load the customer's segment mapping once
    if _CUSTOMER_SEGMENTS is None:
        segments = pd.read_csv("data/processed/customer_segments.csv")
        _CUSTOMER_SEGMENTS = segments.set_index("customer_id")["segment"].to_dict()

    customer_id = order_dict["customer_id"]

    if customer_id not in _CUSTOMER_SEGMENTS:
        raise ValueError(f"No customer segment found for {customer_id}.")

    # Convert the input order into a DataFrame
    order_df = pd.DataFrame([order_dict])

    # Ensure order_date is a datetime before feature engineering
    order_df["order_date"] = pd.to_datetime(
        order_df["order_date"]
    )

    # Build the Part A features
    featured_order = build_features(order_df)

    # Attach the customer's segment
    featured_order["segment"] = _CUSTOMER_SEGMENTS[customer_id]

    # Apply the same encoding and column selection used during training
    featured_order = pd.get_dummies(
        featured_order,
        columns=["segment", "distance_band"],
        dtype=int
    )

    featured_order = featured_order.drop(
        columns=[
            "refund_requested", "customer_id", "order_id",
            "order_date", "city", "membership_level"
        ],
        errors="ignore"
    )

    # Load and cache the champion model
    if "v2" not in _MODEL_CACHE:
        _MODEL_CACHE["v2"] = load_model("v2")

    artifact = _MODEL_CACHE["v2"]

    # Match the exact 40 training columns
    X = featured_order.reindex(
        columns=artifact["feature_columns"],
        fill_value=0
    )

    # Apply the scaler only when the selected model requires one
    if artifact["scaler"] is not None:
        X = artifact["scaler"].transform(X)

    probability = artifact["model"].predict_proba(X)[0, 1]

    return float(probability)


def predict_batch(input_csv, output_csv):
    """
    Predict refund-risk probabilities for every order in an input CSV.

    Writes the original input columns plus refund-risk probabilities
    and risk flags to output_csv.

    Returns a DataFrame containing the probabilities.
    """
    orders = pd.read_csv(input_csv)

    # Keep the original data for the output file.
    output_data = orders.copy()

    # The target must not be passed to predict_one().
    prediction_orders = orders.drop(
        columns=["refund_requested"],
        errors="ignore"
    )

    # Predict each order using the same function as real-time prediction.
    probabilities = [
        predict_one(order_dict)
        for order_dict in prediction_orders.to_dict(orient="records")
    ]

    # Add probabilities and threshold-based flags.
    output_data["refund_risk_probability"] = probabilities
    output_data["risk_flag"] = [
        probability >= RISK_THRESHOLD
        for probability in probabilities
    ]

    # Save the results.
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_data.to_csv(output_path, index=False)

    # Return probabilities as a DataFrame.
    return pd.DataFrame({
        "refund_risk_probability": probabilities
    })
    
    