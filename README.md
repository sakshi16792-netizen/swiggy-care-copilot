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

Run these steps from the repository root, in order:

1. Install the pinned project dependencies:

       pip install -r requirements.txt

2. Generate the raw datasets:

       python src/generate_data.py

3. Open the project workflow notebook:

       Google Colab notebook "notebooks/Copy of Swiggy_Care_Copilot.ipynb"

   Run the notebook cells in order to reproduce data preparation,
   feature engineering, modelling, evaluation and the documented outputs.

4. Start the API:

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

The following dependencies are pinned in `requirements.txt`
to support reproducible project setup.

| Dependency | Version |
|---|---|
| NumPy | 2.4.6 |
| pandas | 2.2.3 |
| scikit-learn | 1.6.1 |
| XGBoost | 3.4.1 |
| joblib | 1.6.0 |
| NLTK | 3.10.4 |
| PyTorch | 2.14.1+cpu |
| sentence-transformers | 5.7.0 |
| FastAPI | 0.168.1 |
| Uvicorn | 0.57.0 |
| Pydantic | 2.14.4 |

Install dependencies using:

    pip install -r requirements.txt
#### Additional single-order equivalence check

A fresh comparison using order `ORD001627` confirmed that individual
and batch predictions match within the required tolerance of 1e-9.

- Individual prediction: 0.32180994749069214
- Batch prediction: 0.3218099474906921
- Absolute difference: 5.551115123125783e-17
- Result: PASS

## Results Summary

| Project part | Evaluation result |
|---|---|
| Part B - Refund risk | Champion: tuned XGBoost; CV ROC AUC: 0.7714 |
| Part B - Decision threshold | 0.2 |
| Part B - Test cost | INR 6,570 (lowest evaluated cost) |
| Part C - Ticket classification | Sentence Embeddings + MLP macro-F1: 0.9779 |
| Part D - Policy retrieval | Hit@1: 83.3%; Hit@3: 91.7% |

These results were obtained using synthetic project data.
They should not be interpreted as guaranteed real-world performance.

## Model Card

**Intended use:** Support customer-care teams by identifying
potential refund risk, classifying support tickets and retrieving
relevant care-policy information.

**Data:** The project uses synthetic datasets. Results may not
generalise to real customer populations or operational conditions.

**Evaluation:** The refund-risk champion achieved a cross-validation
ROC AUC of 0.7714. The ticket classifier achieved a macro-F1 of
0.9779. Policy retrieval achieved Hit@1 of 83.3% and Hit@3 of 91.7%.

**Fairness findings:** The Metro and Tier-2 evaluation showed
differences in predicted risky share, recall and precision.
The Tier-2 group had only 18 actual positive cases, so its
metrics should be interpreted cautiously.

**Limitations:** Synthetic data, limited evaluation groups,
possible data drift and differences between test and real-world
conditions limit generalisation.

**Human oversight:** Predictions must support human review.
A model prediction must not independently determine whether
a customer receives a refund.

See `docs/model_card.md` for the detailed model card.

## Monitoring and Retraining

The following are proposed review triggers. They are not
currently claimed to be active production alerts. Thresholds
should be calibrated using an appropriate baseline.

| Signal | Proposed investigation trigger |
|---|---|
| API errors | Error rate exceeds 5% over a 15-minute window |
| Missing or invalid input data | Rate exceeds 2% of incoming records |
| Model performance | ROC AUC or recall falls by 0.05 or more from the validation baseline |
| Data drift | Population Stability Index exceeds 0.2 for an important feature |
| Group performance | Recall gap between monitored groups exceeds 10 percentage points |

Investigate the cause before retraining. Retraining should use
validated, appropriately versioned data, followed by model
evaluation, fairness checks and approval before deployment.

See `docs/monitoring.md` for the monitoring plan.

## Versioning

Git should track source code, notebooks, configuration files,
documentation, API definitions and small project metadata files.

DVC is suitable for tracking large datasets and model artifacts
without storing every large binary file directly in Git.
DVC is not currently documented as configured in this project.

Training-data versioning matters because a model's results depend
on the exact data used for training and evaluation. Recording data
versions helps reproduce experiments, compare models and investigate
changes in model performance.

## Responsible AI Checklist

| Checklist item | Status | Evidence or reason |
|---|---|---|
| Data representativeness | Not met | Synthetic data cannot establish representativeness of real customers. |
| Missing data and outliers handled | Not met | Missing values were handled during cleaning; outlier treatment should be reviewed in the audit documentation. |
| Bias evaluated on all groups | Not met | Metro and Tier-2 were compared, but this does not cover all possible groups. |
| Stability under cross-validation | Met | Cross-validation was used for model evaluation. |
| Explainability | Not met | Model documentation is available; confirm that feature-level explanations are included in the modelling report. |
| Privacy | Met | Project datasets are synthetic and do not contain real customer records. |
| Human oversight for high-risk decisions | Met | Model predictions are intended to support human review, not independently decide refunds. |
| Continuous monitoring | Not met | A proposed monitoring plan exists, but active production monitoring has not been established. |
