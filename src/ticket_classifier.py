
import torch
import torch.nn as nn
import numpy as np
from sentence_transformers import SentenceTransformer
from src.text import clean_text


# Define the MLP architecture
class TicketMLP(nn.Module):
    def __init__(self, input_dim=384, num_classes=6):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, num_classes)
        )

    def forward(self, x):
        return self.network(x)


# Class order matches sklearn LabelEncoder's alphabetical order
CLASS_NAMES = [
    "app_or_account",
    "food_quality",
    "late_delivery",
    "payment_failure",
    "refund_status",
    "wrong_or_missing_item"
]

# Load trained models once
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

classifier = TicketMLP()
classifier.load_state_dict(
    torch.load("models/ticket_mlp_v1.pt", map_location="cpu")
)
classifier.eval()


def classify_ticket(text):
    """Return the predicted ticket category and confidence."""

    cleaned_text = " ".join(clean_text(text))

    embedding = embedding_model.encode(
        [cleaned_text],
        convert_to_numpy=True
    )

    input_tensor = torch.tensor(
        embedding,
        dtype=torch.float32
    )

    with torch.no_grad():
        logits = classifier(input_tensor)
        probabilities = torch.softmax(logits, dim=1)

    predicted_index = int(torch.argmax(probabilities, dim=1).item())

    category = CLASS_NAMES[predicted_index]
    confidence = float(probabilities[0, predicted_index].item())

    return {
        "category": category,
        "confidence": round(confidence, 4)
    }
