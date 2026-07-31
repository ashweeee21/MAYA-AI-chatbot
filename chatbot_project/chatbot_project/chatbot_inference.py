"""
Inference module: loads trained artifacts and answers a user message.
"""
import pickle
import json
import random

from data.preprocess import clean_text

CONFIDENCE_THRESHOLD = 0.35  # below this, use fallback response


class ChatbotEngine:
    def __init__(self, model_dir="models"):
        with open(f"{model_dir}/vectorizer.pkl", "rb") as f:
            self.vectorizer = pickle.load(f)
        with open(f"{model_dir}/best_model.pkl", "rb") as f:
            self.model = pickle.load(f)
        with open(f"{model_dir}/label_encoder.pkl", "rb") as f:
            self.label_encoder = pickle.load(f)
        with open(f"{model_dir}/responses.json", "r", encoding="utf-8") as f:
            self.responses = json.load(f)

    def predict_intent(self, message: str):
        cleaned = clean_text(message)
        X = self.vectorizer.transform([cleaned])

        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(X)[0]
            best_idx = probs.argmax()
            confidence = float(probs[best_idx])
        else:
            # fallback for models without predict_proba
            best_idx = self.model.predict(X)[0]
            confidence = 1.0

        tag = self.label_encoder.inverse_transform([best_idx])[0]
        return tag, confidence

    def get_response(self, message: str):
        tag, confidence = self.predict_intent(message)

        if confidence < CONFIDENCE_THRESHOLD:
            tag = "fallback"

        response = random.choice(self.responses[tag])
        return {
            "response": response,
            "intent": tag,
            "confidence": round(confidence, 3),
        }


if __name__ == "__main__":
    bot = ChatbotEngine()
    test_messages = [
        "hi there",
        "I forgot my portal password",
        "when is the final exam",
        "how much are my fees",
        "what time is my chemistry class",
        "asdkjaskjd random gibberish",
        "thank you so much",
    ]
    for msg in test_messages:
        result = bot.get_response(msg)
        print(f"USER: {msg}")
        print(f"  -> intent={result['intent']} (conf={result['confidence']})")
        print(f"  -> BOT: {result['response']}\n")
