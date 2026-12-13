# Data Audit Report

## 1. Raw dataset shapes

| Dataset | Rows | Columns |
|---|---:|---:|
| Orders | 4080 | 21 |
| Tickets | 900 | 4 |

## 2. Duplicate rows

The raw orders dataset contains 80 fully duplicated rows.

## 3. Missing values

| Column | Missing values |
|---|---:|
| order_id | 0 |
| customer_id | 0 |
| order_date | 0 |
| order_hour | 0 |
| city | 0 |
| city_tier | 0 |
| cuisine_category | 0 |
| membership_level | 0 |
| payment_mode | 0 |
| weather | 0 |
| items_count | 0 |
| order_value_inr | 0 |
| delivery_distance_km | 0 |
| promised_eta_min | 0 |
| actual_delivery_min | 0 |
| restaurant_rating | 169 |
| customer_age | 195 |
| customer_tenure_days | 0 |
| orders_last_90d | 0 |
| avg_order_value_inr | 0 |
| refund_requested | 0 |

## 4. Column data types

| Column | Data type |
|---|---|
| order_id | object |
| customer_id | object |
| order_date | object |
| order_hour | int64 |
| city | object |
| city_tier | object |
| cuisine_category | object |
| membership_level | object |
| payment_mode | object |
| weather | object |
| items_count | int64 |
| order_value_inr | int64 |
| delivery_distance_km | float64 |
| promised_eta_min | int64 |
| actual_delivery_min | int64 |
| restaurant_rating | float64 |
| customer_age | float64 |
| customer_tenure_days | int64 |
| orders_last_90d | int64 |
| avg_order_value_inr | int64 |
| refund_requested | int64 |

## 5. Numeric summary

The numeric summary was generated using pandas `df.describe()` on the raw orders dataset.

## 6. Initial observations

- The raw orders dataset has 4,080 rows and 21 columns.
- There are 80 fully duplicated rows.
- The restaurant_rating column has 169 missing values.
- The customer_age column has 195 missing values.
- The order_date column is currently stored as text and will be converted to datetime during cleaning.
