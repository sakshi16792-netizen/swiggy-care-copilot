
import re


def section_chunker(text):
    """
    Split the policy handbook into one chunk per policy section.
    Each chunk retains its policy ID and heading.
    """
    heading_pattern = re.compile(
        r"(?m)^## (P\d{2}) - (.+)$"
    )

    matches = list(heading_pattern.finditer(text))
    chunks = []

    for i, match in enumerate(matches):
        start = match.start()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        policy_id = match.group(1)
        section_text = text[start:end].strip()

        chunks.append({
            "chunk_id": policy_id,
            "policy_id": policy_id,
            "text": section_text
        })

    return chunks


def fixed_size_chunker(text, size=200):
    """
    Split the complete handbook into consecutive fixed-size chunks.
    The final chunk may contain fewer than 200 characters.
    """
    chunks = []

    for start in range(0, len(text), size):
        end = min(start + size, len(text))

        chunks.append({
            "chunk_id": f"FIXED_{len(chunks) + 1:03d}",
            "text": text[start:end]
        })

    return chunks


def cosine_sim(a, b):
    """Calculate cosine similarity between two vectors."""
    import numpy as np

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)
