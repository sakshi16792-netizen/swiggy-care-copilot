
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
