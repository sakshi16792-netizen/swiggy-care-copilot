
# Exploratory Data Analysis (EDA) Findings

## 1. Five-Number Summary

|     |   order_value_inr |   delivery_distance_km |   actual_delivery_min |   restaurant_rating |
|:----|------------------:|-----------------------:|----------------------:|--------------------:|
| min |             95    |                    0.4 |                    13 |                 2.5 |
| 25% |            244.75 |                    2.4 |                    39 |                 3.7 |
| 50% |            312    |                    3.7 |                    49 |                 4.1 |
| 75% |            430    |                    5.4 |                    59 |                 4.4 |
| max |           8874    |                   14   |                   290 |                 5   |

## 2. Skewness Analysis

Skewness values:

|                      |   Skewness |
|:---------------------|-----------:|
| order_value_inr      |  12.342    |
| actual_delivery_min  |   2.62939  |
| delivery_distance_km |   1.05935  |
| restaurant_rating    |  -0.138545 |

**Most skewed column:** `order_value_inr`

**Reason:** It has a longer right tail, with some unusually high values.

## 3. Outlier Counts (1.5 × IQR Method)

|                      |   Outlier Count |
|:---------------------|----------------:|
| order_value_inr      |             421 |
| delivery_distance_km |             106 |
| actual_delivery_min  |             108 |
| restaurant_rating    |              13 |

## 4. Numeric Correlations with Refund Requested

|                      |   Correlation with refund_requested |
|:---------------------|------------------------------------:|
| actual_delivery_min  |                          0.334324   |
| restaurant_rating    |                         -0.120365   |
| order_hour           |                          0.0769163  |
| items_count          |                          0.0511569  |
| orders_last_90d      |                         -0.03367    |
| avg_order_value_inr  |                          0.0333707  |
| delivery_distance_km |                          0.0197072  |
| promised_eta_min     |                          0.0170142  |
| customer_tenure_days |                         -0.0153894  |
| customer_age         |                         -0.00618309 |
| order_value_inr      |                          0.00040502 |

## 5. Refund Rates by Category

### City Tier

| city_tier   |   Refund Rate |   Orders |
|:------------|--------------:|---------:|
| Metro       |         10.06 |     3242 |
| Tier-2      |         13.13 |      838 |

### Payment Mode

| payment_mode     |   Refund Rate |   Orders |
|:-----------------|--------------:|---------:|
| Card             |         10.95 |      758 |
| Cash on Delivery |         12.07 |      696 |
| UPI              |         10.01 |     2208 |
| Wallet           |         11.48 |      418 |

### Weather

| weather   |   Refund Rate |   Orders |
|:----------|--------------:|---------:|
| Clear     |          9.79 |     3299 |
| Rain      |         14.47 |      781 |

*Refund rates are expressed as percentages.*
