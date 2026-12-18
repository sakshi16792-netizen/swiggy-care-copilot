# Model Monitoring Plan: Swiggy Care Copilot

## 1. Purpose

This document describes a proposed monitoring plan for
the refund-risk prediction model and its supporting API.

The checks below are recommendations. They do not imply
that automated production monitoring or alerts are active.

## 2. API and Operational Monitoring

Track the following measures:

- Number of prediction requests.
- API response times and latency trends.
- API errors and failed requests.
- Missing or invalid input values.
- Percentage of orders flagged as high risk.
- Distribution of prediction probabilities.

Review unusual changes in request volume, latency,
error rates or risk-flag share.

## 3. Model Performance Monitoring

When actual refund outcomes become available, evaluate:

- ROC AUC
- Precision
- Recall
- F1 score
- Confusion matrix
- Probability calibration

Compare results with the model's previous evaluation.
Investigate significant performance deterioration.

## 4. Data Drift Monitoring

Periodically compare incoming data with the training data.

Check:

- Feature distribution changes.
- Changes in missing-value rates.
- Unseen categories.
- Unusual values and outliers.
- Changes in order and delivery patterns.

Investigate substantial changes before relying on
predictions for operational decisions.

## 5. Fairness Monitoring

Review model outcomes across relevant groups,
including Metro and Tier-2 city groups.

Where sufficient labelled data is available, compare:

- Precision
- Recall
- False-positive rates
- False-negative rates
- Percentage of orders flagged as high risk

Interpret group comparisons carefully, especially
when sample sizes are small.

## 6. Suggested Review Triggers

The following are proposed triggers for investigation,
not currently configured automated alerts:

- A noticeable increase in API failures.
- Sustained increase in response latency.
- Unexpected changes in risk-flag share.
- Increased missing or invalid input values.
- Significant data distribution changes.
- Deterioration in evaluation metrics.
- Large differences in group-level performance.

Thresholds should be established using baseline
measurements and operational requirements.

## 7. Model Versioning and Rollback

- Record the active model version for predictions.
- Maintain model history in `models/model_registry.md`.
- Evaluate a new model before replacing the current model.
- Keep the previous validated model available for rollback.
- Document model changes and evaluation results.

## 8. Human Review and Responsible Use

- Treat predictions as decision-support signals.
- Do not deny refunds solely because of a risk prediction.
- Allow customer-care review of individual cases.
- Investigate recurring prediction errors and complaints.
- Protect customer information and minimise data access.

## 9. Review Schedule

A proposed schedule:

- API health and errors: regular operational review.
- Data quality and drift: periodic review.
- Model performance: whenever new labelled outcomes
  become available.
- Fairness: during model evaluation and after material
  changes to data or model versions.

## 10. Current Project Scope

This project uses synthetic datasets.
The monitoring activities described here are a
recommended plan for future evaluation and deployment.
