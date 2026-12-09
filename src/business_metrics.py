"""
Custom Business Metrics & Rupee-Cost Confusion Matrix (PF Owner).
Inspired by Sameer Sir's Project Briefing Transcript.
Classic 2017 Kaggle step-by-step style without lambda functions.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
QUEUES = ["FRAUD", "CARDS", "CHARGES", "TRANSFERS", "TOPUPS", "ACCOUNT", "CASH"]


def compute_custom_metrics(gold_series, pred_series, name):
    """Compute bank-specific business and risk metrics from gold and predicted queues."""
    gold = list(gold_series)
    pred = list(pred_series)
    n = len(gold)

    total_fraud = 0
    fraud_safe = 0
    fraud_missed = 0
    pred_fraud_total = 0
    non_fraud_to_fraud = 0
    total_oos = 0
    oos_to_human = 0
    humans = 0
    normal_misroutes = 0

    for g, p in zip(gold, pred):
        if p == "HUMAN":
            humans += 1
        if p == "FRAUD":
            pred_fraud_total += 1
            if g != "FRAUD":
                non_fraud_to_fraud += 1
        if g == "FRAUD":
            total_fraud += 1
            if p in ("FRAUD", "HUMAN"):
                fraud_safe += 1
            else:
                fraud_missed += 1
        if g == "OUT_OF_SCOPE":
            total_oos += 1
            if p == "HUMAN":
                oos_to_human += 1
        if p != "HUMAN" and p != g:
            normal_misroutes += 1

    human_cost = humans * 12
    error_cost = normal_misroutes * 40 + fraud_missed * 2000
    total_cost_1000 = (human_cost + error_cost) / float(n) * 1000.0
    savings_1000 = 12000.0 - total_cost_1000

    return {
        "system": name,
        "savings_per_1000_Rs": round(savings_1000, 0),
        "savings_%": round(savings_1000 / 12000.0 * 100.0, 1),
        "fraud_safe_%": round(fraud_safe / float(max(1, total_fraud)) * 100.0, 1),
        "fraud_false_alarm_%": round(non_fraud_to_fraud / float(max(1, pred_fraud_total)) * 100.0, 1),
        "oos_rejected_%": round(oos_to_human / float(max(1, total_oos)) * 100.0, 1),
        "error_share_of_cost_%": round(error_cost / float(max(1, human_cost + error_cost)) * 100.0, 1),
    }


def plot_rupee_cost_matrix(gold_series, pred_series, title, out_png):
    """Plot cost-weighted confusion matrix (Rs 2,040 missed fraud, Rs 40 misroute, Rs 12 HUMAN)."""
    true_labels = QUEUES + ["OUT_OF_SCOPE"]
    pred_labels = QUEUES + ["HUMAN"]

    cost_matrix = np.zeros((len(true_labels), len(pred_labels)), dtype=int)
    for g, p in zip(gold_series, pred_series):
        r = true_labels.index(g)
        c = pred_labels.index(p)
        if p == "HUMAN":
            cost_matrix[r, c] += 12
        elif g == "FRAUD" and p != "FRAUD":
            cost_matrix[r, c] += 2040
        elif g != p:
            cost_matrix[r, c] += 40

    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(cost_matrix, cmap="Reds")
    ax.set_xticks(range(len(pred_labels)))
    ax.set_xticklabels(pred_labels, rotation=45, ha="right")
    ax.set_yticks(range(len(true_labels)))
    ax.set_yticklabels(true_labels)
    ax.set_xlabel("Predicted Queue")
    ax.set_ylabel("True Queue")
    ax.set_title(title)

    for r in range(len(true_labels)):
        for c in range(len(pred_labels)):
            val = cost_matrix[r, c]
            if val > 0:
                ax.text(c, r, str(val), ha="center", va="center", color="black", fontsize=8)

    plt.colorbar(im, label="Total Cost (Rs)")
    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_png, dpi=150)
    plt.close(fig)
    print("Saved Rupee-cost matrix to %s" % out_png)


def main():
    val_df = pd.read_csv(ROOT / "data" / "splits" / "val.csv")
    kw_pred = pd.read_csv(ROOT / "results" / "val" / "keyword.csv")["queue"]
    base_pred = pd.read_csv(ROOT / "results" / "val" / "baseline.csv")["queue"]
    neur_pred = pd.read_csv(ROOT / "results" / "val" / "neural.csv")["queue"]

    metrics_df = pd.DataFrame([
        compute_custom_metrics(val_df["queue"], kw_pred, "keyword"),
        compute_custom_metrics(val_df["queue"], base_pred, "baseline (0.70)"),
        compute_custom_metrics(val_df["queue"], neur_pred, "BankingLSTM (0.80)"),
    ])
    out_csv = ROOT / "results" / "val" / "custom_business_metrics.csv"
    metrics_df.to_csv(out_csv, index=False)
    print(metrics_df.to_string(index=False))
    print("\nSaved custom business metrics to %s" % out_csv)

    plot_rupee_cost_matrix(
        val_df["queue"],
        neur_pred,
        "BankingLSTM Rupee-Cost Matrix on Validation (Rs)",
        ROOT / "docs" / "rupee_cost_matrix.png",
    )


if __name__ == "__main__":
    main()
