
from src.rag import get_embedding_model, cosine_sim


MAX_CONTEXT_TOKENS = 150


class Memory:
    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.model = get_embedding_model()

    def add_turn(self, role, text):
        # Store the conversation turn
        self.buffer.append({
            "role": role,
            "text": text
        })

        # Extract key facts from user messages
        if role == "user":
            import re

            name_match = re.search(
                r"\b(?:I am|My name is)\s+([A-Za-z]+)",
                text,
                re.IGNORECASE
            )

            city_match = re.search(
                r"\bfrom\s+([A-Za-z]+)",
                text,
                re.IGNORECASE
            )

            order_match = re.search(
                r"\bORD\d{6}\b",
                text,
                re.IGNORECASE
            )

            if name_match:
                self.key_facts["name"] = name_match.group(1)

            if city_match:
                self.key_facts["city"] = city_match.group(1)

            if order_match:
                self.key_facts["last_order_id"] = order_match.group(0).upper()

            # Embed each user turn for vector recall
            vector = self.model.encode(
                [text],
                convert_to_numpy=True
            )[0]

            self.vector_memory.append({
                "turn_number": sum(1 for turn in self.buffer if turn.get("role") == "user"),
                "text": text,
                "vector": vector.tolist()
            })

    def recall(self, query, k=2):
        """Return the k most similar past user turns."""
        if not self.vector_memory:
            return []

        query_vector = self.model.encode(
            [query],
            convert_to_numpy=True
        )[0]

        results = []

        for item in self.vector_memory:
            score = cosine_sim(query_vector, item["vector"])

            results.append({
                "turn_number": item["turn_number"],
                "text": item["text"],
                "score": score
            })

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:k]

    def history_for_prompt(self):
        """Return the newest conversation turns within the context limit."""
        selected = []
        token_count = 0

        for turn in reversed(self.buffer):
            turn_tokens = len(turn["text"].split())

            if token_count + turn_tokens > MAX_CONTEXT_TOKENS:
                break

            selected.append(turn)
            token_count += turn_tokens

        return list(reversed(selected))
