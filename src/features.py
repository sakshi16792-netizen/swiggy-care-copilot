
import pandas as pd

def build_features(df):
    df = df.copy()

    # Date-time features
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek
    df["is_weekend"] = df["order_dayofweek"].isin([5, 6])

    # Derived features
    df["delay_min"] = (
        df["actual_delivery_min"] - df["promised_eta_min"]
    )
    df["delay_ratio"] = (
        df["delay_min"] / df["promised_eta_min"]
    )
    df["value_per_item"] = (
        df["order_value_inr"] / df["items_count"]
    )

    # Distance bands
    bins = [0, 2, 5, 8, 15]
    labels = ["Short", "Medium", "Long", "Very Long"]

    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=bins,
        labels=labels,
        include_lowest=True
    )

    return df
