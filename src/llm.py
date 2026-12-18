import re
from pathlib import Path

SYSTEM_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "system_prompt.md"
)

# Provisional threshold; calibrate in Task 6.
MIN_SCORE = 0.138075


def build_prompt(query, chunks, history=None):
    """Build a prompt containing policy context and optional memory."""

    template = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

    if chunks is None:
        chunks = []
    elif isinstance(chunks, dict):
        chunks = [chunks]

    context_parts = []

    for chunk in chunks:
        if isinstance(chunk, str):
            source = "MEMORY"
            text = chunk
        else:
            source = (
                chunk.get("source_tag")
                or chunk.get("policy_id")
                or chunk.get("chunk_id")
                or "MEMORY"
            )
            text = chunk.get("text", "")

        source = str(source).strip("[]")

        if source.upper() == "INSUFFICIENT":
            tag = "[INSUFFICIENT]"
        elif source.upper() == "MEMORY":
            tag = "[MEMORY]"
        else:
            match = re.search(r"P\d{2}", source)
            tag = f"[{match.group(0)}]" if match else "[MEMORY]"

        context_parts.append(f"{tag}\n{text}")

    if history:
        if isinstance(history, list):
            for item in history:
                if isinstance(item, dict):
                    memory_text = item.get("text", str(item))
                else:
                    memory_text = str(item)
                context_parts.append(f"[MEMORY]\n{memory_text}")
        else:
            context_parts.append(f"[MEMORY]\n{history}")

    if not context_parts:
        context_parts.append(
            "[INSUFFICIENT]\nNo relevant context was retrieved."
        )

    context_text = "\n\n---\n\n".join(context_parts)

    prompt = template.replace("{{QUERY}}", str(query))
    prompt = prompt.replace("{{CONTEXT}}", context_text)

    return prompt


def mock_llm(prompt):
    """
    Deterministic mock.
    Uses only the first context chunk and cites its source.
    """

    context_match = re.search(
        r"(?ms)^## Context\s*\n(.*?)\n## Constraint",
        prompt
    )

    if not context_match:
        return "No policy found for this question."

    context = context_match.group(1).strip()

    # Use only the first chunk.
    first_chunk = re.split(
        r"\n---+\n", context, maxsplit=1
    )[0].strip()

    tag_match = re.match(
        r"^\[(P\d{2}|MEMORY|INSUFFICIENT)\]\s*\n?",
        first_chunk
    )

    if not tag_match:
        return "No policy found for this question."

    source_tag = tag_match.group(1)

    if source_tag == "INSUFFICIENT":
        return "No policy found for this question."

    answer_text = first_chunk[tag_match.end():].strip()

    answer_text = re.sub(
        r"(?m)^##\s*P\d{2}\s*-\s*.*$",
        "",
        answer_text
    ).strip()

    if not answer_text:
        return "No policy found for this question."

    answer_text = " ".join(answer_text.split()[:70])

    return f"{answer_text} [{source_tag}]"


def answer(query):
    """Retrieve policy context and return a mock answer."""

    from src.rag import retrieve

    chunks = retrieve(query, k=3)
    top_score = float(chunks[0]["score"]) if chunks else 0.0

    if not chunks or top_score < MIN_SCORE:
        prompt_chunks = [{
            "chunk_id": "INSUFFICIENT",
            "text": (
                f"Top retrieval score was {top_score:.4f}, "
                f"below minimum score {MIN_SCORE:.4f}."
            )
        }]
    else:
        prompt_chunks = chunks

    prompt = build_prompt(query, prompt_chunks)
    return mock_llm(prompt)
