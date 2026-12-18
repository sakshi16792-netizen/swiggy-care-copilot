# Swiggy Care Copilot

## Overview

Swiggy Care Copilot is a Python-based project that:
- Predicts refund risk for food delivery orders.
- Classifies customer support tickets.
- Answers customer questions using care policies.
- Supports customer-care analysis through an API.

All datasets used in this project are synthetic.

## Setup

Install the required dependencies:

    pip install -r requirements.txt

## How to Reproduce

Run these commands from the repository root:

    pip install -r requirements.txt
    python src/generate_data.py

Run the relevant notebooks and source modules for data
preparation, feature engineering, modelling and evaluation.

Start the API using:

    uvicorn app:app --reload

## Part F - API

The FastAPI application provides these endpoints:

| Endpoint | Purpose |
|---|---|
| GET /health | Checks API health |
| POST /predict-risk | Predicts refund risk for an order |
| POST /triage | Classifies a customer support ticket |
| POST /ask | Answers customer questions with session context |

### Verified API Tests

The following requests returned HTTP 200:

| Endpoint | Observed response time |
|---|---:|
| GET /health | 22.552 ms |
| POST /predict-risk | 195.072 ms |
| POST /triage | 86.637 ms |
| POST /ask | 205.350 ms |

These are observed timings from individual test requests,
not guaranteed production response times.

The ticket triage test classified the sample message as
`late_delivery` with confidence `0.9993`.

The refund-risk test returned a probability of approximately
`0.3218` for order `ORD001627`, above the configured
risk threshold of `0.2`.

### Prediction Performance

Measured in the project execution environment:

| Measurement | Result |
|---|---:|
| predict_one average over 100 calls | 44.9184 ms per order |
| predict_batch for 4,000 orders | 114.4454 seconds |
| predict_batch average | 28.6113 ms per order |

These measurements reflect the tested environment and
workload. They should not be treated as production benchmarks.

### Batch and Real-Time Equivalence

A comparison using 20 orders verified that:

- All 20 predictions matched.
- Maximum probability difference was 0.0.
- All probability differences were within 1e-9.
- All risk flags matched.

### Session Continuity

The `/ask` session continuity test passed.
The same session ID was reused across requests, and the
earlier order ID was available in the second request.

Detailed request-response examples, timings and test
results are recorded in `docs/api_log.md`.

## Model Results

The tuned XGBoost model was selected as the champion model.

- Cross-validation ROC AUC: 0.7714
- Selected risk threshold: 0.2
- Lowest evaluated test-set cost: INR 6,570

These results are from synthetic project data and do not
represent guaranteed performance on real-world data.

See `docs/modelling_report.md` and `docs/model_card.md`
for further details.

## Responsible AI and Monitoring

Model predictions are intended to support human review.
They should not independently determine customer refund
eligibility.

The project includes:
- Model limitations and intended-use documentation.
- Responsible AI considerations.
- A proposed monitoring plan for API health, model quality,
  data drift and group-level performance.

See:
- `docs/model_card.md`
- `docs/monitoring.md`

## Repository Layout

- `data/raw/`: Original generated datasets
- `data/processed/`: Cleaned datasets
- `notebooks/`: Exploration and modelling notebooks
- `src/`: Python source code
- `models/`: Trained models and model registry
- `prompts/`: System prompts
- `docs/`: Project reports and API logs
- `app.py`: FastAPI application

## Project Reports

- `docs/data_audit.md`
- `docs/eda_findings.md`
- `docs/text_report.md`
- `docs/modelling_report.md`
- `docs/rag_report.md`
- `docs/agent_report.md`
- `docs/api_log.md`
- `docs/model_card.md`
- `docs/monitoring.md`

## Versions Used

Python, NumPy and pandas versions are recorded in the
project requirements and execution environment.


### Latest Prediction Equivalence Verification

A fresh comparison using order `ORD001627` confirmed that individual
and batch predictions match within the required tolerance of 1e-9.

- Individual prediction: 0.32180994749069214
- Batch prediction: 0.3218099474906921
- Absolute difference: 5.551115123125783e-17
- Result: PASS
