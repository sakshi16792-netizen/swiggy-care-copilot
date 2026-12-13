import pandas as pd

def read_orders(path):
    return pd.read_csv(path)

def read_tickets(path):
    return pd.read_csv(path)

def audit_orders(df):
    return {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing_values": df.isna().sum(),
        "duplicate_rows": df.duplicated().sum(),
        "numeric_summary": df.describe()
    }

def clean_orders(df):
    # 1. Remove exact duplicate rows, keeping the first occurrence.As Duplicate records can distort statistical analysis and model training.
    df = df.drop_duplicates(keep="first").copy()

    # 2. Convert order_date into datetime using the specified format.As This allows us to extract month, weekday, and other date-related features later.
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        format="%d-%m-%Y"
    )

    # 3. Fill missing restaurant ratings with the median.As ratings are numerical and the median is less affected by unusually high or low values.
    rating_median = df["restaurant_rating"].median()
    df["restaurant_rating"] = df["restaurant_rating"].fillna(rating_median)

    # 4. Fill missing customer ages with the median.As age is numerical, and the median is a reasonable representative value that is less sensitive to extreme observations.
    age_median = df["customer_age"].median()
    df["customer_age"] = df["customer_age"].fillna(age_median)

    # 5. Calculate IQR for order value
    Q1 = df["order_value_inr"].quantile(0.25)
    Q3 = df["order_value_inr"].quantile(0.75)
    IQR = Q3 - Q1

    # 6. Calculate the upper outlier limit
    upper_limit = Q3 + 1.5 * IQR

    # 7. Flag high-value orders without deleting them.As High-value orders may be genuine customer transactions.
    df["is_high_value_order"] = df["order_value_inr"] > upper_limit

    return df
