"""
Preprocessing utilities for the Student Portal Chatbot.
Loads intents.json, cleans text, and returns (X_texts, y_labels).
"""
import json
import re
import string


def load_intents(path="data/intents.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["intents"]


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation, collapse whitespace.

    Apostrophes (straight ' and curly ’) are removed outright rather than
    replaced with a space, so "what's" and "whats" both normalize to
    "whats" and will match each other.
    """
    text = text.lower()
    text = re.sub(r"[’']", "", text)       # drop apostrophes entirely
    text = re.sub(r"[^\w\s]", " ", text)   # remove remaining punctuation
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_dataset(path="data/intents.json"):
    """
    Returns:
        texts: list[str]  -- cleaned pattern sentences
        labels: list[str] -- corresponding intent tags
        responses_by_tag: dict[str, list[str]]
    """
    intents = load_intents(path)
    texts, labels = [], []
    responses_by_tag = {}

    for intent in intents:
        tag = intent["tag"]
        responses_by_tag[tag] = intent["responses"]
        for pattern in intent["patterns"]:
            texts.append(clean_text(pattern))
            labels.append(tag)

    return texts, labels, responses_by_tag


if __name__ == "__main__":
    texts, labels, responses = build_dataset()
    print(f"Total training examples: {len(texts)}")
    print(f"Total intents: {len(set(labels))}")
    print("Sample:", texts[0], "->", labels[0])
