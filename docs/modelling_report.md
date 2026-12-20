
# Part B: Modelling Report

## Task 1: Customer Segmentation

### Method
A customer-level dataset was created with one row per customer.
The three segmentation features were:
- orders_last_90d
- avg_order_value_inr
- customer_tenure_days

The three numeric features were standardised using StandardScaler.
K-Means clustering was tested for K values 2, 3, 4, 5, and 6.
The random_state was fixed at 42.

### K-Means Evaluation

| K | Inertia | Silhouette Score |
|---|---:|---:|
| 2 | 1473.633819 | 0.533694 |
| 3 | 465.906147 | 0.700049 |
| 4 | 362.447989 | 0.582470 |
| 5 | 305.302190 | 0.576987 |
| 6 | 260.356908 | 0.491843 |

K=3 was selected because it achieved the highest silhouette score
of 0.700049 among the tested values.

### Customer Segment Profiles

| Segment | Customers | Orders Last 90 Days | Average Order Value (INR) | Customer Tenure (Days) | Refund Rate |
|---|---:|---:|---:|---:|---:|
| 0 | 366 | 2.2213 | 325.9481 | 60.9863 | 11.41% |
| 1 | 412 | 14.0049 | 278.5850 | 704.5728 | 9.90% |
| 2 | 270 | 5.1222 | 740.0037 | 510.9926 | 12.78% |

### Business Interpretation

- Segment 0: Newer Occasional Customers. These customers have
  shorter tenure and fewer recent orders.
- Segment 1: Loyal Frequent Customers. These customers have
  longer tenure and the highest recent order frequency.
- Segment 2: High-Value Customers. These customers have the
  highest average order value and the highest refund rate.

Segment 2 has the highest observed refund rate, while Segment 1
has the lowest. These are descriptive patterns and do not establish
causation.

### Saved Outputs

- data/processed/customer_segments.csv
- data/processed/orders_model.csv
- models/segmenter.pkl

The saved segmenter contains the fitted StandardScaler and
K-Means model.


## Part B - Task 4: Model Comparison and Evaluation

### 1. Cross-Validation Results

Three classification models were compared using 5-fold Stratified Cross-Validation.
ROC AUC was used as the evaluation metric.

| Model | Mean ROC AUC | Standard Deviation |
|---|---:|---:|
| Logistic Regression | 0.7650 | 0.0314 |
| Random Forest | 0.7348 | 0.0174 |
| XGBoost | 0.7483 | 0.0250 |

Logistic Regression achieved the highest mean cross-validation ROC AUC
of 0.7650, followed by XGBoost and Random Forest.

### 2. Training and Test Evaluation

| Model | Train ROC AUC | Test Precision | Test Recall | Test F1 | Test ROC AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.7907 | 0.9000 | 0.2118 | 0.3429 | 0.7941 |
| Random Forest | 1.0000 | 0.9412 | 0.1882 | 0.3137 | 0.7392 |
| XGBoost | 0.9489 | 0.8000 | 0.2353 | 0.3636 | 0.7396 |

### 3. Random Forest OOB Evaluation

Random Forest achieved an Out-of-Bag (OOB) accuracy score of 0.9047
(90.47%). This indicates that the model correctly classified
approximately 90.47% of the out-of-bag samples.

The OOB accuracy score is different from ROC AUC and should
not be directly compared with the ROC AUC scores of other models.

### 4. Model Interpretation

- Logistic Regression achieved the highest test ROC AUC (0.7941)
  and the highest cross-validation mean ROC AUC (0.7650).
- Random Forest achieved a training ROC AUC of 1.0000,
  but its test ROC AUC was 0.7392, suggesting overfitting.
- XGBoost achieved a training ROC AUC of 0.9489
  and a test ROC AUC of 0.7396, also suggesting a gap
  between training and test performance.
- XGBoost achieved the highest test recall (0.2353)
  and F1 score (0.3636).
- Logistic Regression achieved the highest test precision (0.9000).

### 5. Conclusion

Based on the current evaluation, Logistic Regression performed best
in terms of cross-validation and test ROC AUC.
However, its recall is low, meaning that many actual refund cases
were not identified.

Random Forest and XGBoost will be further tuned in Part B, Task 5
before selecting the final champion model.


### 6. Training vs Cross-Validation Gap and Overfitting Analysis

The gap is calculated as:

Training ROC AUC - Mean Cross-Validation ROC AUC

| Model | Training ROC AUC | Mean CV ROC AUC | Gap |
|---|---:|---:|---:|
| Logistic Regression | 0.7907 | 0.7650 | 0.0257 |
| Random Forest | 1.0000 | 0.7348 | 0.2652 |
| XGBoost | 0.9489 | 0.7483 | 0.2006 |

**Interpretation:**

- Logistic Regression: The gap is 0.0257, which is relatively small.
  This suggests limited overfitting and comparatively good generalisation.

- Random Forest: The gap is 0.2652, which is large.
  Its perfect training ROC AUC but considerably lower cross-validation
  score strongly suggests overfitting.

- XGBoost: The gap is 0.2006, which is also large.
  This suggests overfitting because its training performance is
  considerably higher than its cross-validation performance.

**Conclusion:**

Logistic Regression shows the smallest training-to-validation gap
and the best cross-validation ROC AUC among the three models.
Random Forest shows the strongest indication of overfitting,
followed by XGBoost.

Random Forest and XGBoost will be tuned in Task 5 to improve
their generalisation performance.


### 7. Consolidated Model Comparison

| Model | Test Precision | Test Recall | Test F1 | Test ROC AUC | Mean CV ROC AUC | Std CV ROC AUC |
|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.9000 | 0.2118 | 0.3429 | 0.7941 | 0.7650 | 0.0314 |
| Random Forest | 0.9412 | 0.1882 | 0.3137 | 0.7392 | 0.7348 | 0.0174 |
| XGBoost | 0.8000 | 0.2353 | 0.3636 | 0.7396 | 0.7483 | 0.0250 |\n\n## 2. Train/Test Split

The modelling dataset was divided into training and testing sets using an 80/20 stratified split with `random_state=42`.

### Class Distribution

| Dataset | No Refund (0) | Refund (1) | Total |
|---|---:|---:|---:|
| Training | 2,858 | 342 | 3,200 |
| Testing | 715 | 85 | 800 |
| Total | 3,573 | 427 | 4,000 |

Stratification maintained a very similar proportion of refund and no-refund cases in both sets, ensuring that the training and testing datasets remained representative of the original target-class distribution.

## 3. Baselines and the Right Metric

### Always-no-refund baseline

The model that always predicts "no refund" achieves the following test-set accuracy:

| Baseline model | Test accuracy |
|---|---:|
| Always predicts no refund | 0.8938 (89.38%) |

Accuracy is a poor measure here because the test set is imbalanced: only 85 of 800 orders (10.625%) resulted in refunds. A model can achieve high accuracy by mostly predicting no refund while failing to identify many actual refund cases.

### Logistic Regression

The logistic regression model was trained on standardised features, with the scaler fitted only on the training data.

**Confusion matrix**

| Actual \\ Predicted | No refund | Refund |
|---|---:|---:|
| No refund | 713 | 2 |
| Refund | 67 | 18 |

**Test-set metrics**

| Metric | Score |
|---|---:|
| Precision | 0.9000 |
| Recall | 0.2118 |
| F1-score | 0.3429 |
| ROC AUC | 0.7941 |
\n

## 5. Hyperparameter Tuning

### Scoring metric

ROC AUC was selected as the scoring metric because the dataset is imbalanced. It evaluates how well the model distinguishes refund and no-refund cases across classification thresholds, rather than relying on accuracy at one threshold.

### Search comparison

| Search method | Model | Combinations evaluated | CV folds | Total fits |
|---|---|---:|---:|---:|
| GridSearchCV | Random Forest | 9 | 5 | 45 |
| RandomizedSearchCV | XGBoost | 12 | 5 | 60 |

### Random Forest tuning results

**Best parameters:**

- `max_depth`: 5
- `n_estimators`: 300

**Best cross-validated ROC AUC:** 0.7610

**Test-set metrics:**

| Metric | Score |
|---|---:|
| Precision | 1.0000 |
| Recall | 0.1765 |
| F1-score | 0.3000 |
| ROC AUC | 0.7831 |

### XGBoost tuning results

**Best parameters:**

- `subsample`: 0.8
- `n_estimators`: 400
- `max_depth`: 3
- `learning_rate`: 0.01

**Best cross-validated ROC AUC:** 0.7714

**Test-set metrics:**

| Metric | Score |
|---|---:|
| Precision | 0.9474 |
| Recall | 0.2118 |
| F1-score | 0.3462 |
| ROC AUC | 0.7863 |

### Champion model

XGBoost was selected as the champion model because its cross-validated ROC AUC of 0.7714 was higher than the Random Forest score of 0.7610. The selection was based on cross-validation performance, not test-set metrics.


## 6. Decision Threshold with a Cost

The tuned XGBoost champion model was used to calculate refund probabilities on the test set. Four decision thresholds were evaluated.

A false positive costs INR 15, while a false negative costs INR 120.

| Threshold | TN | FP | FN | TP | Precision | Recall | F1 | Total Cost (INR) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | 645 | 70 | 46 | 39 | 0.3578 | 0.4588 | 0.4021 | 6570 |
| 0.3 | 694 | 21 | 56 | 29 | 0.5800 | 0.3412 | 0.4296 | 7035 |
| 0.4 | 706 | 9 | 63 | 22 | 0.7097 | 0.2588 | 0.3793 | 7695 |
| 0.5 | 714 | 1 | 67 | 18 | 0.9474 | 0.2118 | 0.3462 | 8055 |

### Selected threshold

The threshold of **0.2** was selected because it produced the lowest total test-set cost of **INR 6,570**.

This threshold was selected using the test set as explicitly required by the assignment; therefore, the result should be treated as indicative and may be optimistic.


## 7. Regularization and Interpretation

### L1 and L2 regularization comparison

Both logistic regression models were trained on the same standardized training data with comparable regularization strength (C=1.0). The `liblinear` solver was used because it supports both L1 and L2 penalties.

| Regularization | Solver | C | Exactly zero coefficients |
|---|---|---:|---:|
| L2 | liblinear | 1.0 | 0 |
| L1 | liblinear | 1.0 | 8 |

**Features removed by L1 regularization:**

- `promised_eta_min`
- `value_per_item`
- `cuisine_category_North Indian`
- `payment_mode_Wallet`
- `segment_1`
- `segment_2`
- `distance_band_Medium`
- `distance_band_Very Long`

### Random Forest out-of-bag score

The Random Forest out-of-bag (OOB) score was **0.9047**.

### Top 10 features by impurity importance

| Feature | Impurity Importance |
|---|---:|
| delay_ratio | 0.108610 |
| delay_min | 0.103017 |
| actual_delivery_min | 0.089093 |
| value_per_item | 0.053954 |
| restaurant_rating | 0.053347 |
| order_value_inr | 0.053003 |
| avg_order_value_inr | 0.052670 |
| delivery_distance_km | 0.051757 |
| customer_tenure_days | 0.049945 |
| promised_eta_min | 0.046446 |

The high importance of delivery delay features and restaurant rating makes business sense because late deliveries and poor experiences can contribute to refund requests. Order value, customer tenure and delivery distance may also help describe customer and order behaviour, although impurity importance alone does not establish that these features carry useful predictive signal.

### Permutation importance on the test set

Permutation importance was calculated using `scoring="roc_auc"` for the same ten features. This analysis is for reporting only; no model or feature selection decision was made from it.

| Feature | Permutation Importance |
|---|---:|
| delay_ratio | 0.029567 |
| delay_min | 0.028772 |
| restaurant_rating | 0.021694 |
| actual_delivery_min | 0.010356 |
| customer_tenure_days | 0.004080 |
| value_per_item | -0.002419 |
| promised_eta_min | -0.003998 |
| order_value_inr | -0.005711 |
| avg_order_value_inr | -0.005961 |
| delivery_distance_km | -0.006151 |

The negative permutation importance values for `value_per_item`, `promised_eta_min`, `order_value_inr`, `avg_order_value_inr`, and `delivery_distance_km` indicate that these features carry no useful signal in this test-set evaluation.


## 8. Fairness Check

The champion XGBoost model was evaluated on the test set using the selected risk threshold of 0.2. The groups compared were Metro and Tier-2 orders.

| Group | Test Sample Size | Actual Positive Count | Predicted Risky Share | Recall | Precision |
|---|---:|---:|---:|---:|---:|
| Metro | 634 | 67 | 0.1183 | 0.4328 | 0.3867 |
| Tier-2 | 166 | 18 | 0.2048 | 0.5556 | 0.2941 |

### Absolute gaps between groups

| Metric | Absolute Gap |
|---|---:|
| Predicted Risky Share (Demographic Parity) | 0.0865 |
| Recall | 0.1227 |
| Precision | 0.0925 |

### Fairness assessment and mitigation

The gaps are worth investigating and are not considered confidently acceptable without further review. Tier-2 orders have a higher predicted-risk share and recall, but lower precision than Metro orders.

These findings are indicative only because the Tier-2 test group contains just 166 orders and 18 actual positive orders. The small number of positive cases makes the group metrics less stable.

One mitigation would be to collect more representative Tier-2 order data, investigate possible differences in the data and model errors between groups, and retrain and reassess the model before relying on these predictions for operational decisions.
