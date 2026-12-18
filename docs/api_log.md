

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
