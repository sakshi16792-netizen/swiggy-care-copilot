
# Data Audit Report

## 1. Dataset Overview

| Metric | Result |
|---|---:|
| Rows | 4080 |
| Columns | 21 |
| Duplicate Rows | 80 |

## 2. Missing Values

|                      |   Missing Values |
|:---------------------|-----------------:|
| order_id             |                0 |
| customer_id          |                0 |
| order_date           |                0 |
| order_hour           |                0 |
| city                 |                0 |
| city_tier            |                0 |
| cuisine_category     |                0 |
| membership_level     |                0 |
| payment_mode         |                0 |
| weather              |                0 |
| items_count          |                0 |
| order_value_inr      |                0 |
| delivery_distance_km |                0 |
| promised_eta_min     |                0 |
| actual_delivery_min  |                0 |
| restaurant_rating    |              169 |
| customer_age         |              195 |
| customer_tenure_days |                0 |
| orders_last_90d      |                0 |
| avg_order_value_inr  |                0 |
| refund_requested     |                0 |

## 3. Column Data Types

|                      | Data Type   |
|:---------------------|:------------|
| order_id             | object      |
| customer_id          | object      |
| order_date           | object      |
| order_hour           | int64       |
| city                 | object      |
| city_tier            | object      |
| cuisine_category     | object      |
| membership_level     | object      |
| payment_mode         | object      |
| weather              | object      |
| items_count          | int64       |
| order_value_inr      | int64       |
| delivery_distance_km | float64     |
| promised_eta_min     | int64       |
| actual_delivery_min  | int64       |
| restaurant_rating    | float64     |
| customer_age         | float64     |
| customer_tenure_days | int64       |
| orders_last_90d      | int64       |
| avg_order_value_inr  | int64       |
| refund_requested     | int64       |

## 4. Numeric Summary

|       |   order_hour |   items_count |   order_value_inr |   delivery_distance_km |   promised_eta_min |   actual_delivery_min |   restaurant_rating |   customer_age |   customer_tenure_days |   orders_last_90d |   avg_order_value_inr |   refund_requested |
|:------|-------------:|--------------:|------------------:|-----------------------:|-------------------:|----------------------:|--------------------:|---------------:|-----------------------:|------------------:|----------------------:|-------------------:|
| count |   4080       |    4080       |          4080     |             4080       |         4080       |             4080      |         3911        |      3885      |               4080     |        4080       |              4080     |        4080        |
| mean  |     17.2833  |       3.58922 |           397.344 |                4.13203 |           36.5123  |               50.9583 |            4.08405  |        40.7977 |                557.574 |          10.913   |               370.72  |           0.106863 |
| std   |      3.78039 |       1.58362 |           370.4   |                2.36874 |            9.91718 |               18.8397 |            0.491884 |        13.8887 |                293.422 |           5.77506 |               184.174 |           0.308977 |
| min   |     10       |       1       |            95     |                0.4     |           15       |               13      |            2.5      |        18      |                  3     |           1       |               156     |           0        |
| 25%   |     14       |       2       |           244.75  |                2.4     |           29       |               39      |            3.7      |        28      |                417.75  |           5       |               262     |           0        |
| 50%   |     18       |       3       |           312     |                3.7     |           35       |               49      |            4.1      |        41      |                588     |          13       |               298.5   |           0        |
| 75%   |     20       |       5       |           430     |                5.4     |           42       |               59      |            4.4      |        53      |                755     |          15       |               355     |           0        |
| max   |     23       |       9       |          8874     |               14       |           80       |              290      |            5        |        65      |               1309     |          22       |               963     |           1        |


## Task 5: Data Cleaning Decisions

### 1. Duplicate removal

The raw orders dataset contained 4080 rows.
After removing exact duplicate rows and keeping the first occurrence,
the dataset contained 4000 rows.

A total of 80 duplicate rows were removed.
This prevents repeated records from distorting the analysis.

### 2. Date conversion

The `order_date` column was converted to datetime using the format
`%d-%m-%Y`. This allows date-based features such as month and weekday
to be extracted correctly.

### 3. Missing-value treatment

| Column | Missing before filling (after deduplication) | Filling method | Value used |
|---|---:|---|---:|
| restaurant_rating | 165 | Median | 4.1 |
| customer_age | 189 | Median | 41.0 |

The median was selected because these are numerical columns and the
median is less affected by unusually high or low values than the mean.
It provides a representative value for filling missing observations.

### 4. IQR outlier treatment

The IQR method was used to identify unusual order values.

- Q1: 245.00
- Q3: 429.00
- IQR: 184.00
- Lower fence: -31.00
- Upper fence: 705.00
- Values below the lower fence: 0
- Values above the upper fence: 410

The `is_high_value_order` column flags values outside these two fences.
Outliers were flagged rather than deleted because unusually large
transactions may represent genuine customer orders and can be useful
for analysis.

### 5. Final cleaning validation

| Validation | Result |
|---|---:|
| Final rows | 4000 |
| Final columns | 22 |
| Missing values | 0 |
| Duplicate order IDs | 0 |
| IQR outlier flags | 410 |

The cleaned dataset was saved as
`data/processed/orders_clean.csv`.

## 6. Modelling and Data Preparation Notes

### Scaling and data leakage

Feature scaling is performed later during model training rather than during the initial data-cleaning stage. Scaling parameters should be learned only from the training data and then applied to validation and test data. This prevents information from the test set from leaking into the training process and helps ensure an honest evaluation of model performance.

### Known simplification

For this project, cleaning and customer segmentation statistics are calculated using all available rows by design. This is a known simplification of the workflow. In a production machine-learning pipeline, data-dependent preprocessing statistics should generally be learned from training data only and then applied consistently to unseen data.
