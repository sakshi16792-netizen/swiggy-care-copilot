# Part E: Customer Care Agent Report

## 1. Agent Architecture

The Swiggy Customer Care Copilot uses a single-agent architecture.
The agent follows four stages: Perceive, Reason, Act, and Observe.

The agent uses four customer-care tools:
- `get_order_details`: Retrieves order information.
- `check_delay_compensation`: Calculates compensation based on delivery delay.
- `predict_refund_risk`: Estimates refund risk.
- `search_policy`: Retrieves relevant customer-care policies.

The agent is implemented in `src/agent.py`, the tools are in
`src/tools.py`, and conversation memory is implemented in `src/memory.py`.

## 2. Tool Selection Rules

| Condition | Tool selected |
|---|---|
| A valid order ID is provided | `get_order_details` and `check_delay_compensation` |
| Refund risk assessment is required for an applicable ticket category | `predict_refund_risk` |
| The user asks a policy-related question | `search_policy` |
| The user asks about lateness or compensation and a remembered order ID exists | `get_order_details` and `check_delay_compensation` |
| The user asks a technical-support question | `search_policy` |
| The message is empty or the order ID is malformed | No tool; politely refuse |
| A valid but unknown order ID is provided | Call `get_order_details` only; politely refuse if not found |
| The user asks a greeting or a memory question | No external tool; use greeting or memory handling |

## 3. Agent Stages

- **Perceive:** Receives the user message, validates it, extracts an order ID, and identifies the ticket category.
- **Reason:** Applies explicit routing rules and selects the tools required for the request. It can also use a remembered order ID when the user refers to an earlier order.
- **Act:** Executes the selected tools and records their results. Invalid messages do not trigger tools. Unknown orders stop after the order lookup.
- **Observe:** Combines tool results or recalled memory, builds the prompt, and generates the final response.

## 4. Input Validation

The agent checks messages and order IDs before tool execution.

| Test input | Expected behavior | Result |
|---|---|---|
| Malformed order ID: ORD00026 | Polite validation message; no tools | Passed |
| Valid but unknown order ID: ORD999999 | Call `get_order_details` once; politely report not found | Passed |
| Empty message | Polite refusal; no tools | Validation rule implemented |

Malformed order IDs are rejected before tool execution. A valid but unknown order ID is looked up once and does not trigger other tools.

## 5. Memory Architecture

The Memory class in `src/memory.py` maintains three types of memory:

1. **Conversation buffer:** Stores each user and assistant turn.
2. **Key-fact memory:** Stores useful facts such as customer name, city, and last order ID.
3. **Vector memory:** Creates an embedding for each user turn and uses cosine similarity to retrieve relevant earlier messages.

The prompt history is limited by `MAX_CONTEXT_TOKENS = 150`.
The history view includes the newest turns that fit within the limit.
Older turns remain stored in the full conversation buffer and vector memory and can still be retrieved.

In the 12-turn session:
- Total conversation buffer entries: 24 (12 user and 12 assistant turns).
- User-turn vector memories: 12.
- Final key facts: name = Aarav, city = Pune, last order ID = ORD000266.
- Final prompt-history size: approximately 131 whitespace-separated tokens.
- Older history was excluded from the limited prompt view as the conversation grew, but remained available in memory.

## 6. Twelve-Turn Scripted Session

All 12 messages were executed in one shared Memory session.

| Turn | User message | Answer / result | Tools called |
|---|---|---|---|
| 1 | Hi, I am Aarav from Pune. | Greeting using the name Aarav. | None |
| 2 | My order ORD000266 was very late. | Delay 104 minutes; compensation INR 100; P01. | get_order_details, check_delay_compensation |
| 3 | Will I get any compensation for it? | Remembered ORD000266; compensation INR 100; P01. | get_order_details, check_delay_compensation, search_policy |
| 4 | Also what is the refund timeline for UPI? | UPI refund takes 2–3 business days after approval; P02. | search_policy |
| 5 | Can I use two promo codes next time? | Only one promo code can be applied; P08. | search_policy |
| 6 | How do I change my registered mobile number? | Change through account settings after OTP verification; P09. | search_policy |
| 7 | Do Gold members get free delivery? | Free delivery on orders above INR 199; P11. | search_policy |
| 8 | The app freezes on the cart page. | Update the app and clear its cache; technical ticket if the issue continues; P10. | search_policy |
| 9 | What is the cancellation fee after the restaurant accepts? | Cancellation fee is 50% after restaurant acceptance; P07. | search_policy |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order? | COD is available only up to INR 2,000; P06. | search_policy |
| 11 | Remind me which order I complained about and what is my name? | Recalled Aarav and ORD000266. | None |
| 12 | What did I ask earlier about changing my number? | Recalled the earlier registered mobile-number question. | None |

### Memory and Context Measurements

The following measurements were printed during the scripted run.
Prompt-history token counts are approximate whitespace-separated word counts, not model-tokenizer counts.

| Turn | Buffer entries | Prompt-history count | Older turns dropped |
|---|---:|---:|---|
| 1 | 2 | 18 | No |
| 2 | 4 | 46 | No |
| 3 | 6 | 75 | No |
| 4 | 8 | 128 | No |
| 5 | 10 | 145 | No |
| 6 | 12 | 130 | Yes |
| 7 | 14 | 115 | Yes |
| 8 | 16 | 148 | Yes |
| 9 | 18 | 131 | Yes |
| 10 | 20 | 134 | Yes |
| 11 | 22 | 136 | Yes |
| 12 | 24 | 131 | Yes |

Turn 11 correctly recalled the customer's name and complained-about order after older turns had been excluded from the prompt history.

Turn 12 correctly retrieved the earlier question about changing the registered mobile number using vector memory.

## 7. Eight Scenario Evaluation Tests

| Scenario | Expected result | Actual result | Status |
|---|---|---|---|
| ORD000266 | 104-minute delay; INR 100; P01 | 104 minutes; INR 100; P01 | Passed |
| ORD000047 | 58-minute delay; INR 50; P01 | 58 minutes; INR 50; P01 | Passed |
| ORD000009 | 30-minute delay; INR 50; P01 | 30 minutes; INR 50; P01 | Passed |
| ORD000001 | 29-minute delay; INR 0; P01 | 29 minutes; INR 0; P01 | Passed |
| ORD000002 | 8-minute delay; INR 0; P01 | 8 minutes; INR 0; P01 | Passed |
| ORD999999 | Only get_order_details; polite refusal | Only get_order_details; not-found response | Passed |
| ORD00026 | Invalid format; no tools | Invalid-format response; no tools | Passed |
| Card refund timeline | search_policy; P02 | search_policy; P02; 5–7 business days | Passed |

Overall result: 8 out of 8 scenario tests passed.

## 8. Architecture Decision

A single agent is appropriate because the current customer-care workflow has a clear sequence of validation, reasoning, tool execution, and response generation.
Keeping the workflow in one agent makes routing and tool execution easier to understand and test.
The four tools cover the current order, compensation, refund-risk, and policy tasks.
The memory module provides conversation history, persistent key facts within the session, and semantic recall.
The Observe stage combines the selected tool results and relevant memory into a response.
The 150-token prompt-history limit controls how much recent conversation is included in the prompt.
Older conversation turns remain available through the buffer and vector memory.
If the system grows, specialist agents could be introduced for order management, refunds, policy support, and technical support.
A coordinator could then route requests to the appropriate specialist and combine their responses.

## 9. Conclusion

The Part E Task 2 agent loop and memory implementation was tested using a 12-turn scripted conversation and eight individual scenarios.
The tests demonstrated order lookup, compensation calculation, policy retrieval, input validation, tool selection, and memory recall.
The implementation passed all eight individual scenario tests.
