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


## Part E - Scenario Evaluation

All eight evaluation scenarios passed.

| # | Scenario | Tools called | Result |
|---|---|---|---|
| 1 | ORD000266 was delivered so late | get_order_details, check_delay_compensation | Delay 104 min, INR 100, P01 - Pass |
| 2 | ORD000047 arrived late | get_order_details, check_delay_compensation | Delay 58 min, INR 50, P01 - Pass |
| 3 | ORD000009 reached after a long wait | get_order_details, check_delay_compensation | Delay 30 min, INR 50, P01 - Pass |
| 4 | ORD000001 was a bit late | get_order_details, check_delay_compensation | Delay 29 min, INR 0 - Pass |
| 5 | ORD000002 was fine | get_order_details, check_delay_compensation | Delay 8 min, INR 0 - Pass |
| 6 | ORD999999 never reached me | get_order_details only | Order not found; polite refusal - Pass |
| 7 | Where is ORD00026? | No tools | Malformed ID rejected - Pass |
| 8 | How long does a card refund take? | search_policy | Policy P02 retrieved - Pass |

## Single Agent versus Multiple Agents

A single agent was selected because this project has a limited set of customer-care tasks and four clearly defined tools.
A single agent makes routing, validation, memory management and debugging easier.
It also avoids unnecessary communication overhead between multiple agents.
For a larger production system, separate specialist agents could improve modularity.
An Order Agent could retrieve order details and delivery information.
A Compensation Agent could calculate eligible compensation using order data.
A Policy Agent could retrieve relevant policy documents and explain them.
A Memory Agent could maintain customer facts and retrieve earlier conversation turns.
The main agent would pass the customer message and order ID to the appropriate specialist.
Specialists would return structured results to the main agent, which would prepare the final response.


## Part E - Scripted 12-Turn Conversation

One shared Memory session was used for all twelve turns.

| Turn | User message | Agent answer / result | Tools called |
|---|---|---|---|
| 1 | Hi, I am Aarav from Pune. | Hello, Aarav! How can I help you with your Swiggy order today? | None |
| 2 | My order ORD000266 was very late. | Order ORD000266: promised 30 min, actual 134 min, delay 104 min. Compensation INR 100 under P01. | get_order_details, check_delay_compensation |
| 3 | Will I get any compensation for it? | Recalled ORD000266: delay 104 min and compensation INR 100 under P01. | get_order_details, check_delay_compensation, search_policy |
| 4 | Also what is the refund timeline for UPI? | UPI refunds take 2 to 3 business days after approval. | search_policy |
| 5 | Can I use two promo codes next time? | Only one promo code can be applied to an order. | search_policy |
| 6 | How do I change my registered mobile number? | Change the number in account settings after OTP verification using the existing number. | search_policy |
| 7 | Do Gold members get free delivery? | Gold members get free delivery on orders above INR 199. | search_policy |
| 8 | The app freezes on the cart page. | Update the app and clear its cache. If the issue continues, care logs a technical ticket. | search_policy |
| 9 | What is the cancellation fee after the restaurant accepts? | A cancellation fee of 50% of the order value applies after restaurant acceptance. | search_policy |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order? | COD is available only up to INR 2000. | search_policy |
| 11 | Remind me which order I complained about and what is my name? | Name: Aarav. City: Pune. Last order: ORD000266. Recalled Turn 2 with similarity 0.4922. | None |
| 12 | What did I ask earlier about changing my number? | Recalled the registered mobile number question from Turn 6 with similarity 0.5552. | None |

### Memory and Context-Window Evidence

The full conversation buffer retained all turns, while the prompt history was limited to 150 whitespace-separated tokens.

| Turn | Full buffer tokens | Prompt-view tokens | Older turns dropped? |
|---|---:|---:|---|
| 1 | 18 | 18 | No |
| 2 | 46 | 46 | No |
| 3 | 75 | 75 | No |
| 4 | 128 | 128 | No |
| 5 | 163 | 145 | Yes |
| 6 | 205 | 130 | Yes |
| 7 | 243 | 115 | Yes |
| 8 | 284 | 148 | Yes |
| 9 | 336 | 131 | Yes |
| 10 | 377 | 134 | Yes |
| 11 | 414 | 130 | Yes |
| 12 | 450 | 114 | Yes |

### Memory Components Used

- Key-fact memory stored the customer name Aarav, city Pune and last order ID ORD000266.
- Turn 3 used the remembered order ID to retrieve order details and calculate compensation.
- Turn 11 used key-fact memory to answer after older turns had left the prompt view.
- Vector memory retrieved Turn 6 for Turn 12 with cosine similarity 0.5552.
- The conversation buffer retained all turns even when older turns were excluded from the prompt view.


## Part E - Input Validation Tests

Three validation cases were tested using fresh Memory sessions.

| Test | Input | Tools called | Result |
|---|---|---|---|
| 1 | `Where is ORD00026?` | None | Malformed order ID politely rejected - Pass |
| 2 | Whitespace-only message (`   `) | None | Empty message politely rejected - Pass |
| 3 | `ORD999999 never reached me` | get_order_details only | Order-not-found response returned politely - Pass |

All three validation cases passed. Invalid and empty inputs were rejected without tool calls. A well-formed but unknown order ID triggered exactly one order lookup and returned a polite refusal.
