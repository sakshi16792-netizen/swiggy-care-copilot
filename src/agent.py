
import re

from src.ticket_classifier import classify_ticket
from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)
from src.llm import build_prompt, mock_llm
from src.memory import Memory


def extract_order_id(message):
    """Extract a correctly formatted order ID."""
    match = re.search(r"\bORD\d{6}\b", message, re.IGNORECASE)
    return match.group(0).upper() if match else None


def is_malformed_order_id(message):
    """Detect malformed order IDs without matching the word 'order'."""
    candidates = re.findall(
        r"\bORD(?=[A-Za-z0-9]*\d)[A-Za-z0-9]*\b",
        message,
        re.IGNORECASE
    )

    for candidate in candidates:
        if not re.fullmatch(r"ORD\d{6}", candidate, re.IGNORECASE):
            return True

    return False


def validate_message(message):
    """Reject empty messages and malformed order IDs."""
    if not isinstance(message, str) or not message.strip():
        return "Please enter a message so I can help you."

    if is_malformed_order_id(message):
        return "The order ID format is invalid. Please provide an ID like ORD000266."

    return None


def reason(message, order_id, category, memory):
    """Choose tools using explicit customer-care routing rules."""

    tools_to_call = []
    thoughts = []
    lower_message = message.lower()

    remembered_order = memory.key_facts.get("last_order_id")

    if order_id:
        thoughts.append(f"Valid order ID detected: {order_id}.")
        tools_to_call.extend([
            "get_order_details",
            "check_delay_compensation"
        ])

        if category in ["refund_status", "food_quality", "wrong_or_missing_item"]:
            tools_to_call.append("predict_refund_risk")

    elif remembered_order and any(
        word in lower_message
        for word in ["late", "delay", "compensation"]
    ):
        order_id = remembered_order
        thoughts.append(f"Using remembered order ID: {order_id}.")
        tools_to_call.extend([
            "get_order_details",
            "check_delay_compensation"
        ])

    policy_keywords = [
        "policy", "refund", "payment", "cancel",
        "compensation", "how long", "eligible",
        "promo code", "mobile number", "registered number",
        "free delivery", "cash on delivery", "cod",
        "restaurant accepts", "delivery fee", "app", "freezes", "freeze", "cart page", "technical issue", "not working"
    ]

    if any(word in lower_message for word in policy_keywords):
        thoughts.append("Policy-related question detected.")
        tools_to_call.append("search_policy")

    if not tools_to_call:
        thoughts.append("No order-specific or policy tool is required.")

    return {
        "order_id": order_id,
        "tools": list(dict.fromkeys(tools_to_call)),
        "thought": " ".join(thoughts)
    }

def act(tool_names, order_id, message):
    """Execute selected tools and record their observations."""

    tool_functions = {
        "get_order_details": get_order_details,
        "check_delay_compensation": check_delay_compensation,
        "predict_refund_risk": predict_refund_risk,
        "search_policy": search_policy
    }

    results = {}
    trace = []

    for tool_name in tool_names:
        if tool_name == "search_policy":
            action_input = message
        else:
            action_input = order_id

        result = tool_functions[tool_name](action_input)
        results[tool_name] = result

        trace.append({
            "thought": f"Executing {tool_name}.",
            "action": tool_name,
            "action_input": action_input,
            "observation": result
        })

    return results, trace


def act(tool_names, order_id, message):
    """Execute selected tools, stopping if an order does not exist."""

    tool_functions = {
        "get_order_details": get_order_details,
        "check_delay_compensation": check_delay_compensation,
        "predict_refund_risk": predict_refund_risk,
        "search_policy": search_policy
    }

    results = {}
    trace = []

    for tool_name in tool_names:
        action_input = message if tool_name == "search_policy" else order_id

        result = tool_functions[tool_name](action_input)
        results[tool_name] = result

        trace.append({
            "thought": f"Executing {tool_name}.",
            "action": tool_name,
            "action_input": action_input,
            "observation": result
        })

        # Stop if the order ID is valid in format but not found.
        if (
            tool_name == "get_order_details"
            and isinstance(result, dict)
            and result.get("error")
        ):
            break

    return results, trace


def observe(message, results, memory, memory_first=False):
    """Combine tool results with memory context."""

    lower_message = message.strip().lower()

    if lower_message.startswith(("hi", "hello", "hey")):
        name = memory.key_facts.get("name")
        if name:
            return f"Hello, {name}! How can I help you with your Swiggy order today?"
        return "Hello! How can I help you with your Swiggy order today."

    chunks = []
    details = results.get("get_order_details", {})
    compensation = results.get("check_delay_compensation", {})
    risk = results.get("predict_refund_risk", {})

    if isinstance(details, dict) and details.get("error"):
        chunks.append({
            "source_tag": "MEMORY",
            "text": (
                f"{details.get('error')} I could not locate this order. "
                "Please check the order ID and try again."
            )
        })
    elif details:
        combined_text = (
            f"Order ID: {details.get('order_id')}. "
            f"City: {details.get('city')}. "
            f"Promised delivery: {details.get('promised_eta_min')} minutes. "
            f"Actual delivery: {details.get('actual_delivery_min')} minutes. "
            f"Delay: {details.get('delay_min')} minutes. "
        )

        if compensation:
            combined_text += (
                f"Compensation: INR {compensation.get('compensation_inr', 0)}. "
                f"Policy: {compensation.get('policy_id', 'P01')}. "
            )

        if risk:
            combined_text += (
                f"Refund risk probability: {risk.get('risk_probability')}. "
                f"High risk: {risk.get('is_high_risk')}. "
            )

        chunks.append({
            "source_tag": compensation.get("policy_id", "MEMORY"),
            "text": combined_text
        })

    if "search_policy" in results:
        policy_result = results["search_policy"]

        if isinstance(policy_result, dict):
            policy_chunks = policy_result.get("results", [])
        elif isinstance(policy_result, list):
            policy_chunks = policy_result
        else:
            policy_chunks = []

        for item in policy_chunks:
            chunks.append({
                "source_tag": item.get("policy_id", item.get("chunk_id", "MEMORY")),
                "text": item.get("text", str(item))
            })

    memory_parts = [
        f"Customer name: {memory.key_facts.get('name', 'Unknown')}.",
        f"Customer city: {memory.key_facts.get('city', 'Unknown')}.",
        f"Last order ID: {memory.key_facts.get('last_order_id', 'Unknown')}."
    ]

    recalled = [
        item for item in memory.recall(message, k=2)
        if item.get("text", "").strip().lower() != message.strip().lower()
    ]

    if recalled:
        memory_parts.append(
            "Relevant earlier conversation: " +
            "; ".join(
                f"Turn {item.get('turn_number', 'Unknown')}: "
                f"{item.get('text', '')} "
                f"(cosine similarity: {item.get('score', 0):.4f})"
                for item in recalled
            )
        )

    # Keep memory after actionable order and policy context.
    chunks.append({
        "source_tag": "MEMORY",
        "text": " ".join(memory_parts)
    })

    return mock_llm(build_prompt(
        query=message,
        chunks=chunks,
        history=memory.history_for_prompt()
    ))

def run_agent(message, session=None):
    """Run the customer-care agent through Perceive, Reason, Act and Observe."""

    if session is None:
        session = Memory()

    trace = []

    # Store the user turn.
    session.add_turn("user", message if isinstance(message, str) else str(message))

    # PERCEIVE: validate and understand the message.
    validation_error = validate_message(message)

    if validation_error:
        session.add_turn("AI", validation_error)

        trace.append({
            "thought": "Message validation failed.",
            "action": "none",
            "action_input": message,
            "observation": validation_error
        })

        return {
            "answer": validation_error,
            "trace": trace,
            "tools_called": [],
            "session": session
        }

    order_id = extract_order_id(message)

    classification = classify_ticket(message)

    if isinstance(classification, dict):
        category = classification.get("category", "")
    elif isinstance(classification, (tuple, list)):
        category = classification[0]
    else:
        category = str(classification)

    trace.append({
        "thought": "Message validated and ticket category identified.",
        "action": "perceive",
        "action_input": {
            "message": message,
            "order_id": order_id,
            "category": category
        },
        "observation": "Perception completed."
    })

    # REASON: select the tools.
    decision = reason(
        message,
        order_id,
        category,
        session
    )

    trace.append({
        "thought": decision["thought"],
        "action": "reason",
        "action_input": decision["tools"],
        "observation": "Tool selection completed."
    })

    # ACT: call the selected tools.
    results, action_trace = act(
        decision["tools"],
        decision["order_id"],
        message
    )

    trace.extend(action_trace)

    # Determine whether memory should be the first context chunk.
    memory_keywords = [
        "remember", "previous", "earlier",
        "my name", "my city", "what did i say",
        "my order id", "what was my order",
        "which order", "last order"
    ]

    memory_first = any(
        keyword in message.lower()
        for keyword in memory_keywords
    )

    # OBSERVE: use context and tool results to generate an answer.
    answer = observe(
        message,
        results,
        session,
        memory_first=memory_first
    )

    trace.append({
        "thought": "Answer generated using the available context.",
        "action": "observe",
        "action_input": results,
        "observation": answer
    })

    session.add_turn("AI", answer)

    return {
        "answer": answer,
        "trace": trace,
        "tools_called": list(results.keys()),
        "session": session
    }
