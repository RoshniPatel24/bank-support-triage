"""
Single-message triage CLI using saved model without retraining (PF Owner).
Classic step-by-step script style without lambda functions.
"""
import argparse
import re
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = ROOT / "models" / "baseline.joblib"
DEFAULT_THRESHOLD = 0.70


def is_nonsense_or_empty(text):
    """Return True if message is empty, whitespace-only, or has no real words."""
    if text is None or str(text).strip() == "":
        return True
    words = re.findall(r"[a-zA-Z]{2,}", str(text))
    return len(words) == 0


def predict_message(text, model_path=DEFAULT_MODEL, threshold=DEFAULT_THRESHOLD):
    """Route a single message to a queue or HUMAN."""
    if is_nonsense_or_empty(text):
        return "HUMAN", 0.0

    model = joblib.load(model_path)
    probs = model.predict_proba([text])[0]
    best_idx = int(np.argmax(probs))
    conf = float(probs[best_idx])

    if conf < threshold:
        return "HUMAN", conf
    return str(model.classes_[best_idx]), conf


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Route one support message.")
    parser.add_argument("--text", type=str, required=True, help="Customer support message")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    args = parser.parse_args()

    queue, confidence = predict_message(args.text, args.model, args.threshold)
    print("Queue: %s | Confidence: %.4f" % (queue, confidence))
