
import pandas as pd

def build_customer_table(df):
    customer_table = df[
        [
            "customer_id",
            "orders_last_90d",
            "avg_order_value_inr",
            "customer_tenure_days"
        ]
    ].drop_duplicates(subset="customer_id").copy()

    return customer_table

from sklearn.preprocessing import StandardScaler

def standardize_customer_features(customer_table):
    columns = [
        "orders_last_90d",
        "avg_order_value_inr",
        "customer_tenure_days"
    ]

    scaler = StandardScaler()

    scaled_values = scaler.fit_transform(customer_table[columns])

    return scaled_values, scaler
