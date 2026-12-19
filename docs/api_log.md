

## Batch versus real-time prediction

### Performance measurements

| Prediction mode | Measurement | Time |
|---|---|---:|
| `predict_one()` | Average time for 100 calls | 44.9184 ms per order |
| `predict_batch()` | Total time for 4,000 orders | 114.4454 seconds |
| `predict_batch()` | Average time per order | 28.6113 ms |

The batch run returned 4,000 probabilities and wrote the prediction output CSV.
The 20-order acceptance check passed: the maximum difference between individual
and batch in-memory probabilities was 0.0, within the required 1e-9 tolerance.

### Recommended use cases

Use `predict_one()` when a live customer-care interaction needs an immediate risk
probability for one order. It is suitable for real-time chat or an individual
order lookup. Use `predict_batch()` for processing a large file of orders, such
as generating a nightly list of orders for proactive care review. Batch processing
was faster per order in this measured run and writes probabilities and risk flags
for the full input file.


## Part F - API Request and Response Log

The following examples were captured using FastAPI TestClient.
Timings are local test-client measurements and may vary between runs.

### GET /health

**HTTP status:** 200
**Response time:** 22.552 ms

**Response:**
```json
{
  "status": "healthy",
  "service": "Swiggy Care Copilot API"
}
```

### POST /predict-risk

**HTTP status:** 200
**Response time:** 195.072 ms

**Request:**
```json
{
  "order_id": "ORD001627"
}
```

**Response:**
```json
{
  "order_id": "ORD001627",
  "refund_risk_probability": 0.32180994749069214,
  "risk_flag": true,
  "risk_threshold": 0.2
}
```

### POST /triage

**HTTP status:** 200
**Response time:** 86.637 ms

**Request:**
```json
{
  "message": "My food delivery was very late."
}
```

**Response:**
```json
{
  "message": "My food delivery was very late.",
  "category": "late_delivery",
  "confidence": 0.9993
}
```

### POST /ask

**HTTP status:** 200
**Response time:** 205.35 ms

**Request:**
```json
{
  "message": "Hello, I need help with my order."
}
```

**Response:**
```json
{
  "session_id": "ae312ad0-b8ce-4bf8-b032-3acad4d7e790",
  "answer": "Hello! How can I help you with your Swiggy order today.",
  "trace": [
    {
      "thought": "Message validated and ticket category identified.",
      "action": "perceive",
      "action_input": {
        "message": "Hello, I need help with my order.",
        "order_id": null,
        "category": "late_delivery"
      },
      "observation": "Perception completed."
    },
    {
      "thought": "No order-specific or policy tool is required.",
      "action": "reason",
      "action_input": [],
      "observation": "Tool selection completed."
    },
    {
      "thought": "Answer generated using the available context.",
      "action": "observe",
      "action_input": {},
      "observation": "Hello! How can I help you with your Swiggy order today."
    }
  ],
  "tools_called": []
}
```


## Part F - Session Continuity Test

The `/ask` endpoint was tested with two consecutive requests using the same
session ID: `part-f-session-test`.

- First request: submitted order ID `ORD001627`.
- Second request: asked for help with the same order.
- Both requests returned HTTP 200.
- The second response recalled the earlier order ID from conversation memory.
- User turns stored: 2.
- Conversation turns stored: 4.
- Remembered order ID: `ORD001627`.
- The second response included the earlier conversation with cosine similarity 0.4980.

**Result:** Session continuity and memory checks passed.


## Latest Batch vs Individual Prediction Verification

- Test order: ORD001627
- Individual prediction: 0.32180994749069214
- Batch prediction: 0.3218099474906921
- Absolute difference: 5.551115123125783e-17
- Required tolerance: 1e-9
- Result: PASS

The batch output was regenerated using the current prediction pipeline.
Individual and batch predictions match within the required tolerance.


### Batch vs Real-Time Prediction Equivalence

A single cleaned order was used to compare real-time and batch prediction outputs.

| Metric | Result |
|---|---:|
| Real-time prediction | 0.26362407207489014 |
| Batch prediction | 0.26362407207489014 |
| Absolute difference | 0.0 |
| Tolerance | 1e-9 |
| Within tolerance | True |

**Result:** Batch and real-time prediction outputs matched exactly for the tested order.



## Additional API Verification Results

These examples were captured using FastAPI TestClient.
Response times are measured locally and may vary between runs.

**Server start command (from the repository root):**

    uvicorn app:app --reload

### /predict-risk

#### Predict-risk valid: ORD001627

- HTTP status: 200
- Response time: 5173.955 ms

**Request:**

```json
{
  "order_id": "ORD001627"
}
```

**Response:**

```json
{
  "order_id": "ORD001627",
  "refund_risk_probability": 0.26362407207489014,
  "risk_flag": true,
  "risk_threshold": 0.2
}
```

#### Predict-risk valid: ORD001628

- HTTP status: 200
- Response time: 89.048 ms

**Request:**

```json
{
  "order_id": "ORD001628"
}
```

**Response:**

```json
{
  "order_id": "ORD001628",
  "refund_risk_probability": 0.09176018089056015,
  "risk_flag": false,
  "risk_threshold": 0.2
}
```

#### Predict-risk valid: ORD001629

- HTTP status: 200
- Response time: 87.887 ms

**Request:**

```json
{
  "order_id": "ORD001629"
}
```

**Response:**

```json
{
  "order_id": "ORD001629",
  "refund_risk_probability": 0.032622065395116806,
  "risk_flag": false,
  "risk_threshold": 0.2
}
```

#### Predict-risk invalid: unknown order

- HTTP status: 404
- Response time: 44.489 ms

**Request:**

```json
{
  "order_id": "INVALID_ORDER_999"
}
```

**Response:**

```json
{
  "detail": "Order ID was not found."
}
```

### /triage

#### Triage valid example 1

- HTTP status: 200
- Response time: 42438.319 ms

**Request:**

```json
{
  "message": "My food delivery was very late."
}
```

**Response:**

```json
{
  "message": "My food delivery was very late.",
  "category": "late_delivery",
  "confidence": 0.9993
}
```

#### Triage valid example 2

- HTTP status: 200
- Response time: 29.007 ms

**Request:**

```json
{
  "message": "I received the wrong food item."
}
```

**Response:**

```json
{
  "message": "I received the wrong food item.",
  "category": "wrong_or_missing_item",
  "confidence": 1.0
}
```

#### Triage valid example 3

- HTTP status: 200
- Response time: 26.856 ms

**Request:**

```json
{
  "message": "I want a refund for my missing item."
}
```

**Response:**

```json
{
  "message": "I want a refund for my missing item.",
  "category": "refund_status",
  "confidence": 1.0
}
```

#### Triage invalid: empty message

- HTTP status: 422
- Response time: 5.686 ms

**Request:**

```json
{
  "message": ""
}
```

**Response:**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

### /ask

#### Ask valid example 1

- HTTP status: 200
- Response time: 2759.484 ms

**Request:**

```json
{
  "message": "Hello, I need help with my order.",
  "session_id": "api-log-test-1"
}
```

**Response:**

```json
{
  "session_id": "api-log-test-1",
  "answer": "Hello! How can I help you with your Swiggy order today.",
  "trace": [
    {
      "thought": "Message validated and ticket category identified.",
      "action": "perceive",
      "action_input": {
        "message": "Hello, I need help with my order.",
        "order_id": null,
        "category": "late_delivery"
      },
      "observation": "Perception completed."
    },
    {
      "thought": "No order-specific or policy tool is required.",
      "action": "reason",
      "action_input": [],
      "observation": "Tool selection completed."
    },
    {
      "thought": "Answer generated using the available context.",
      "action": "observe",
      "action_input": {},
      "observation": "Hello! How can I help you with your Swiggy order today."
    }
  ],
  "tools_called": []
}
```

#### Ask valid example 2

- HTTP status: 200
- Response time: 487.507 ms

**Request:**

```json
{
  "message": "My order is delayed. What can I do?",
  "session_id": "api-log-test-2"
}
```

**Response:**

```json
{
  "session_id": "api-log-test-2",
  "answer": "Customer name: Unknown. Customer city: Unknown. Last order ID: Unknown. [MEMORY]",
  "trace": [
    {
      "thought": "Message validated and ticket category identified.",
      "action": "perceive",
      "action_input": {
        "message": "My order is delayed. What can I do?",
        "order_id": null,
        "category": "late_delivery"
      },
      "observation": "Perception completed."
    },
    {
      "thought": "No order-specific or policy tool is required.",
      "action": "reason",
      "action_input": [],
      "observation": "Tool selection completed."
    },
    {
      "thought": "Answer generated using the available context.",
      "action": "observe",
      "action_input": {},
      "observation": "Customer name: Unknown. Customer city: Unknown. Last order ID: Unknown. [MEMORY]"
    }
  ],
  "tools_called": []
}
```

#### Ask valid example 3

- HTTP status: 200
- Response time: 377.683 ms

**Request:**

```json
{
  "message": "Can you explain the refund policy?",
  "session_id": "api-log-test-3"
}
```

**Response:**

```json
{
  "session_id": "api-log-test-3",
  "answer": "Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]",
  "trace": [
    {
      "thought": "Message validated and ticket category identified.",
      "action": "perceive",
      "action_input": {
        "message": "Can you explain the refund policy?",
        "order_id": null,
        "category": "refund_status"
      },
      "observation": "Perception completed."
    },
    {
      "thought": "Policy-related question detected.",
      "action": "reason",
      "action_input": [
        "search_policy"
      ],
      "observation": "Tool selection completed."
    },
    {
      "thought": "Executing search_policy.",
      "action": "search_policy",
      "action_input": "Can you explain the refund policy?",
      "observation": {
        "query": "Can you explain the refund policy?",
        "results": [
          {
            "chunk_id": "P02",
            "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
            "score": 0.4383821432917419
          },
          {
            "chunk_id": "P12",
            "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
            "score": 0.40047365762933534
          },
          {
            "chunk_id": "P05",
            "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
            "score": 0.37581264391458424
          }
        ]
      }
    },
    {
      "thought": "Answer generated using the available context.",
      "action": "observe",
      "action_input": {
        "search_policy": {
          "query": "Can you explain the refund policy?",
          "results": [
            {
              "chunk_id": "P02",
              "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
              "score": 0.4383821432917419
            },
            {
              "chunk_id": "P12",
              "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
              "score": 0.40047365762933534
            },
            {
              "chunk_id": "P05",
              "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
              "score": 0.37581264391458424
            }
          ]
        }
      },
      "observation": "Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]"
    }
  ],
  "tools_called": [
    "search_policy"
  ]
}
```

#### Ask invalid: empty message

- HTTP status: 422
- Response time: 6.061 ms

**Request:**

```json
{
  "message": "",
  "session_id": "api-log-invalid"
}
```

**Response:**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

