"""
TF-IDF + Logistic Regression baseline and threshold sweep (BO Owner).
Classic step-by-step script style without lambda functions.
"""
import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent.parent
SEED = 42
DEFAULT_THRESHOLD = 0.55


def train_baseline(train_csv, model_out):
    """Train TF-IDF + Logistic Regression on in-scope training messages."""
    df = pd.read_csv(train_csv)
    in_scope = df[df["queue"] != "OUT_OF_SCOPE"].copy()

    X_train = in_scope["text"].fillna("")
    y_train = in_scope["queue"]

    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=20000)),
        ("clf", LogisticRegression(max_iter=1000, random_state=SEED, C=2.0)),
    ])
    model.fit(X_train, y_train)

    model_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_out)
    print("Saved baseline model to %s (trained on %d in-scope rows)" % (model_out, len(in_scope)))
    return model


def predict_with_threshold(model, input_csv, out_csv, threshold):
    """Predict queue or HUMAN if max probability < threshold."""
    df = pd.read_csv(input_csv)
    texts = df["text"].fillna("")
    probs = model.predict_proba(texts)
    classes = model.classes_

    preds = []
    confs = []
    for i in range(len(df)):
        best_idx = int(np.argmax(probs[i]))
        best_prob = float(probs[i][best_idx])
        if best_prob >= threshold:
            preds.append(classes[best_idx])
        else:
            preds.append("HUMAN")
        confs.append(round(best_prob, 4))

    out_df = pd.DataFrame({
        "id": df["id"],
        "queue": preds,
        "confidence": confs,
    })
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_csv, index=False)
    print("Wrote %d baseline predictions (threshold=%.2f) to %s" % (len(out_df), threshold, out_csv))
    return out_df


def sweep_thresholds(model, val_csv, sweep_csv):
    """Sweep confidence thresholds on validation and save trade-off metrics."""
    df = pd.read_csv(val_csv)
    probs = model.predict_proba(df["text"].fillna(""))
    classes = model.classes_
    gold = df["queue"].values
    n = len(gold)

    top_classes = []
    max_probs = []
    for i in range(n):
        best_idx = int(np.argmax(probs[i]))
        top_classes.append(classes[best_idx])
        max_probs.append(float(probs[i][best_idx]))

    records = []
    thresholds = [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85]
    for thr in thresholds:
        auto_count = 0
        misroute_count = 0
        fraud_missed = 0
        oos_auto = 0
        human_count = 0

        for i in range(n):
            if max_probs[i] >= thr:
                pred = top_classes[i]
                auto_count += 1
                if pred != gold[i]:
                    misroute_count += 1
                if gold[i] == "FRAUD" and pred != "FRAUD":
                    fraud_missed += 1
                if gold[i] == "OUT_OF_SCOPE":
                    oos_auto += 1
            else:
                human_count += 1

        cost = (misroute_count * 40 + human_count * 12 + fraud_missed * 2000) / float(n) * 1000.0
        auto_share = auto_count / float(n)
        if auto_count > 0:
            mis_rate = misroute_count / float(auto_count)
        else:
            mis_rate = 0.0

        records.append({
            "threshold": thr,
            "auto_share": round(auto_share, 4),
            "misroute_rate": round(mis_rate, 4),
            "fraud_missed": fraud_missed,
            "oos_auto": oos_auto,
            "cost_per_1000": round(cost, 2),
        })

    sweep_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(sweep_csv, index=False)
    print("Saved threshold sweep to %s" % sweep_csv)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", type=Path, default=ROOT / "data" / "splits" / "train.csv")
    parser.add_argument("--val", type=Path, default=ROOT / "data" / "splits" / "val.csv")
    parser.add_argument("--model", type=Path, default=ROOT / "models" / "baseline.joblib")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "val" / "baseline.csv")
    parser.add_argument("--sweep", type=Path, default=ROOT / "results" / "val" / "baseline_sweep.csv")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    parser.add_argument("--predict-only", action="store_true")
    parser.add_argument("--input", type=Path, default=None)
    args = parser.parse_args()

    if args.predict_only:
        loaded_model = joblib.load(args.model)
        predict_with_threshold(loaded_model, args.input, args.out, args.threshold)
    else:
        trained_model = train_baseline(args.train, args.model)
        predict_with_threshold(trained_model, args.val, args.out, args.threshold)
        sweep_thresholds(trained_model, args.val, args.sweep)
