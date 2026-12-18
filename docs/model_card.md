# Model Card: Swiggy Care Copilot Refund-Risk Model

## 1. Model Overview

The refund-risk model estimates the probability that an order
will result in a refund request.

The model is part of the Swiggy Care Copilot project and is
intended to support customer-care analysis and prioritisation.

## 2. Intended Use

- Estimate refund risk for an order.
- Help customer-care teams prioritise cases for review.
- Support analysis of order and delivery patterns.

The prediction is advisory and should not independently
determine whether a customer receives a refund.

## 3. Model Details

- Model artifact: `models/model_v2.pkl`
- Model version: v2
- Model type: XGBoost champion model
- Number of input features: 40
- Scaler: None
- Prediction function: `predict_one()`
- Batch prediction function: `predict_batch()`
- Risk threshold: 0.2

## 4. Input Features

The model uses order, customer, delivery and engineered features,
including:

- Order value and number of items
- Delivery distance and delivery time
- Promised delivery time
- Restaurant rating and customer information
- Delay-related features
- Membership-level encoding
- City tier, cuisine, payment mode and weather
- Customer segment and distance band

## 5. Training and Evaluation

The project compared Logistic Regression, Random Forest
and XGBoost models.

The tuned XGBoost model was selected as the champion based
on its cross-validation ROC AUC of 0.7714.

The selected decision threshold was 0.2, based on the
lowest evaluated test-set cost of INR 6,570.

These results are based on the project's synthetic dataset
and should not be interpreted as production performance.

## 6. Limitations

- The training data is synthetic and may not represent
  real customer behaviour.
- Model performance may change when data patterns change.
- Predictions can contain false positives and false negatives.
- Evaluation results do not guarantee future performance.
- Group-level performance differences require monitoring.

## 7. Responsible AI Considerations

- Predictions should support, not replace, human review.
- Customers should not be denied refunds solely because
  of a model prediction.
- Sensitive personal information should not be used
  unnecessarily.
- Model performance should be reviewed across relevant groups.
- Prediction errors and customer complaints should be monitored.

## 8. Versioning

The model registry is maintained in `models/model_registry.md`.
The current prediction API uses model version v2.

## 9. Data and Privacy

All datasets in this project are synthetic.
Real customer information should be protected through
appropriate access controls and data-minimisation practices.
