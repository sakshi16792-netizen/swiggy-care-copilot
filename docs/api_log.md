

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
