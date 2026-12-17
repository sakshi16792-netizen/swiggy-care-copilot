
import pandas as pd
from sklearn.model_selection import train_test_split


def split_orders(df):
    # Separate target
    y = df["refund_requested"].astype(int)

    # Remove identifiers and raw text columns
    X = df.drop(columns=[
        "refund_requested",
        "customer_id",
        "order_id",
        "order_date",
        "city",
        "membership_level"
    ])

    # One-hot encode categorical columns
    X = pd.get_dummies(
        X,
        columns=["segment", "distance_band"],
        dtype=int
    )

    # Check that all modelling features are numeric
    non_numeric = X.select_dtypes(
        exclude=["number", "bool"]
    ).columns.tolist()

    if non_numeric:
        raise ValueError(f"Non-numeric columns found: {non_numeric}")

    # Stratified 80/20 split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    return X_train, X_test, y_train, y_test

from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)


def train_logistic(X_train, X_test, y_train, y_test):
    # Fit scaler on training data only
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train logistic regression
    model = LogisticRegression(
        max_iter=1000,
        random_state=42
    )

    model.fit(X_train_scaled, y_train)

    # Predictions on test data
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]

    # Evaluation metrics
    metrics = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, y_prob)
    }

    cm = confusion_matrix(y_test, y_pred)

    return scaler, model, y_pred, y_prob, metrics, cm

from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier


def compare_models(X_train, y_train):

    # 5-fold stratified cross-validation
    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    # Logistic Regression pipeline
    logistic_pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    # Random Forest
    random_forest = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        oob_score=True,
        n_jobs=-1
    )

    # XGBoost
    xgboost_model = XGBClassifier(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        random_state=42,
        eval_metric="logloss",
        n_jobs=-1
    )

    models = {
        "Logistic Regression": logistic_pipeline,
        "Random Forest": random_forest,
        "XGBoost": xgboost_model
    }

    results = []

    for name, model in models.items():

        scores = cross_val_score(
            model,
            X_train,
            y_train,
            cv=cv,
            scoring="roc_auc",
            n_jobs=-1
        )

        results.append({
            "Model": name,
            "Mean ROC AUC": scores.mean(),
            "Std ROC AUC": scores.std()
        })

        print(f"{name}:")
        print("Fold scores:", scores.round(4))
        print("Mean ROC AUC:", round(scores.mean(), 4))
        print("Standard deviation:", round(scores.std(), 4))
        print()

    return pd.DataFrame(results)
