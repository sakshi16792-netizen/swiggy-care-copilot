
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


# Part D - Task 3: Persistent policy store

def get_embedding_model():
    """Load and cache the sentence embedding model."""
    from sentence_transformers import SentenceTransformer

    global _embedding_model

    try:
        return _embedding_model
    except NameError:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        return _embedding_model


def build_section_store(text):
    """Create section chunks with their 384-dimensional embedding vectors."""
    chunks = section_chunker(text)
    model = get_embedding_model()

    embeddings = model.encode(
        [chunk["text"] for chunk in chunks],
        convert_to_numpy=True
    )

    store = []

    for chunk, vector in zip(chunks, embeddings):
        store.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "vector": vector.tolist()
        })

    return store


def save_section_store(store, path="data/processed/policy_chunk_store.json"):
    """Save chunk IDs, original text and vectors in a JSON file."""
    import json
    from pathlib import Path

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(store, file, ensure_ascii=False)

    return str(path)


def load_section_store(path="data/processed/policy_chunk_store.json"):
    """Load the saved policy chunk store from a JSON file."""
    import json

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def retrieve(query, k=3, store="data/processed/policy_chunk_store.json"):
    """Return the top k policy chunks ranked by cosine similarity."""
    from pathlib import Path

    from pathlib import Path

    if isinstance(store, (str, Path)):
        store = load_section_store(store)

    model = get_embedding_model()
    query_vector = model.encode([query], convert_to_numpy=True)[0]

    results = []

    for chunk in store:
        score = cosine_sim(query_vector, chunk["vector"])

        results.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "score": score
        })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:k]


def keyword_retrieve(query, k=3, store="data/processed/policy_chunk_store.json"):
    """
    Rank policy chunks by query-word overlap.
    Converts query words to lowercase and removes English stop words.
    """
    import re
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

    if isinstance(store, str):
        store = load_section_store(store)

    stop_words = set(ENGLISH_STOP_WORDS)

    query_words = {
        word
        for word in re.findall(r"[a-z]+", query.lower())
        if word not in stop_words
    }

    results = []

    for chunk in store:
        chunk_words = set(
            re.findall(r"[a-z]+", chunk["text"].lower())
        )

        score = len(query_words.intersection(chunk_words))

        results.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "score": score
        })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:k]

