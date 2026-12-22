import pandas as pd
import joblib

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


SEGMENT_FEATURES = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]


def build_customer_table(df):
    """Create one row per customer using the segmentation features."""
    required = ["customer_id"] + SEGMENT_FEATURES
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return (
        df[required]
        .drop_duplicates(subset="customer_id")
        .copy()
    )


def standardize_customer_features(customer_table):
    """Standardise the three customer-level segmentation features."""
    scaler = StandardScaler()
    scaled_values = scaler.fit_transform(
        customer_table[SEGMENT_FEATURES]
    )
    return scaled_values, scaler


def evaluate_kmeans(scaled_values):
    """Evaluate K-Means for K values 2 through 6."""
    results = []

    for k in range(2, 7):
        kmeans = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = kmeans.fit_predict(scaled_values)

        results.append({
            "K": k,
            "Inertia": kmeans.inertia_,
            "Silhouette Score": silhouette_score(
                scaled_values, labels
            )
        })

    return pd.DataFrame(results)


def create_segment_profiles(customer_table, orders_model):
    """Create customer-level profiles and order-level refund rates."""
    customer_averages = customer_table.groupby("segment").agg(
        customer_count=("customer_id", "count"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean")
    )

    order_profiles = orders_model.groupby("segment").agg(
        order_count=("order_id", "count"),
        refund_rate=("refund_requested", "mean")
    )

    return customer_averages.join(order_profiles).round(4)


def run_segmentation(
    features,
    output_dir="data/processed",
    model_path="models/segmenter.pkl"
):
    """Run the complete customer segmentation workflow and save outputs."""
    customer_table = build_customer_table(features)

    if len(customer_table) < 6:
        raise ValueError("At least 6 unique customers are required.")

    scaled_values, scaler = standardize_customer_features(
        customer_table
    )

    evaluation_results = evaluate_kmeans(scaled_values)

    final_kmeans = KMeans(
        n_clusters=3,
        random_state=42,
        n_init=10
    )

    customer_table["segment"] = final_kmeans.fit_predict(
        scaled_values
    )

    customer_segments = customer_table[
        ["customer_id", "segment"]
    ].copy()

    orders_model = features.merge(
        customer_segments,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    if orders_model["segment"].isna().any():
        raise ValueError("Some orders could not be assigned a segment.")

    segment_profile = create_segment_profiles(
        customer_table,
        orders_model
    )

    output_dir = Path(output_dir)
    model_path = Path(model_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    orders_model.to_csv(
        output_dir / "orders_model.csv",
        index=False
    )

    customer_segments.to_csv(
        output_dir / "customer_segments.csv",
        index=False
    )

    joblib.dump(
        {
            "scaler": scaler,
            "kmeans": final_kmeans
        },
        model_path
    )

    return {
        "customer_table": customer_table,
        "evaluation_results": evaluation_results,
        "customer_segments": customer_segments,
        "orders_model": orders_model,
        "segment_profile": segment_profile,
        "scaler": scaler,
        "kmeans": final_kmeans
    }
