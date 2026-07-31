"""
Train and evaluate intent classification models for the Student Portal Chatbot.

Compares:
  1. Multinomial Naive Bayes
  2. Logistic Regression
  3. Linear SVM (SVC with linear kernel)

Uses TF-IDF features. Because the dataset is small, evaluation uses
Stratified K-Fold cross-validation (5-fold) rather than a single train/test
split, giving a more reliable estimate of generalization performance.

Outputs:
  - models/vectorizer.pkl
  - models/best_model.pkl
  - models/label_encoder.pkl
  - models/responses.json
  - models/metrics_report.json  (for use in the technical report)
"""
import json
import pickle
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support,
    classification_report, confusion_matrix
)

from data.preprocess import build_dataset


def main():
    texts, labels, responses_by_tag = build_dataset("data/intents.json")

    # Encode labels
    le = LabelEncoder()
    y = le.fit_transform(labels)

    # TF-IDF vectorization (unigrams + bigrams, since patterns are short)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    X = vectorizer.fit_transform(texts)

    candidates = {
        "MultinomialNB": MultinomialNB(alpha=0.3),
        "LogisticRegression": LogisticRegression(max_iter=1000, C=5.0),
        "LinearSVM": SVC(kernel="linear", probability=True, C=1.0),
    }

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    results = {}

    print("=" * 60)
    print("MODEL COMPARISON (5-fold Stratified Cross-Validation)")
    print("=" * 60)

    for name, model in candidates.items():
        y_pred = cross_val_predict(model, X, y, cv=skf)
        acc = accuracy_score(y, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y, y_pred, average="macro", zero_division=0
        )
        results[name] = {
            "accuracy": round(acc, 4),
            "precision_macro": round(precision, 4),
            "recall_macro": round(recall, 4),
            "f1_macro": round(f1, 4),
        }
        print(f"\n{name}")
        print(f"  Accuracy:  {acc:.4f}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  F1-score:  {f1:.4f}")

    # Pick best model by F1 (macro) -- robust to class imbalance
    best_name = max(results, key=lambda k: results[k]["f1_macro"])
    print("\n" + "=" * 60)
    print(f"BEST MODEL: {best_name}")
    print("=" * 60)

    best_model = candidates[best_name]
    best_model.fit(X, y)  # refit on full data for deployment

    # Detailed classification report for the best model (via CV predictions)
    y_pred_best = cross_val_predict(candidates[best_name], X, y, cv=skf)
    report = classification_report(
        y, y_pred_best, target_names=le.classes_, zero_division=0, output_dict=True
    )
    cm = confusion_matrix(y, y_pred_best).tolist()

    # Save artifacts
    with open("models/vectorizer.pkl", "wb") as f:
        pickle.dump(vectorizer, f)
    with open("models/best_model.pkl", "wb") as f:
        pickle.dump(best_model, f)
    with open("models/label_encoder.pkl", "wb") as f:
        pickle.dump(le, f)
    with open("models/responses.json", "w", encoding="utf-8") as f:
        json.dump(responses_by_tag, f, indent=2)

    metrics_report = {
        "model_comparison": results,
        "best_model": best_name,
        "best_model_classification_report": report,
        "confusion_matrix": cm,
        "labels_order": le.classes_.tolist(),
        "dataset_size": len(texts),
        "num_intents": len(set(labels)),
    }
    with open("models/metrics_report.json", "w", encoding="utf-8") as f:
        json.dump(metrics_report, f, indent=2)

    print("\nSaved model artifacts to /models")
    print("Saved metrics_report.json for use in your technical report")


if __name__ == "__main__":
    main()
