"""
Exclusive Day 1 Business Metrics & Rupee-Cost Matrix Generator (PF Owner).
Computes Day 1 metrics (keyword router & TF-IDF baseline) and saves their Rupee-cost matrices.
Classic 2017 Kaggle step-by-step style without lambda functions.
"""
from pathlib import Path

import pandas as pd

from business_metrics import compute_custom_metrics, plot_rupee_cost_matrix

ROOT = Path(__file__).resolve().parent.parent


def main():
    # Step 1: Load validation gold labels and Day 1 system predictions
    val_df = pd.read_csv(ROOT / "data" / "splits" / "val.csv")
    kw_pred = pd.read_csv(ROOT / "results" / "val" / "keyword.csv")["queue"]
    base_pred = pd.read_csv(ROOT / "results" / "val" / "baseline.csv")["queue"]

    # Step 2: Calculate Day 1 custom business metrics table
    day1_df = pd.DataFrame([
        compute_custom_metrics(val_df["queue"], kw_pred, "keyword (Day 1)"),
        compute_custom_metrics(val_df["queue"], base_pred, "baseline 0.70 (Day 1)"),
    ])
    out_csv = ROOT / "results" / "val" / "day1_business_metrics.csv"
    day1_df.to_csv(out_csv, index=False)
    print(day1_df.to_string(index=False))
    print("\nSaved Day 1 metrics table to %s" % out_csv)

    # Step 3: Generate Rupee-cost confusion matrix images for Day 1 systems
    plot_rupee_cost_matrix(
        val_df["queue"],
        kw_pred,
        "Day 1 Keyword Router Rupee-Cost Matrix (Rs)",
        ROOT / "docs" / "rupee_cost_matrix_keyword.png",
    )
    plot_rupee_cost_matrix(
        val_df["queue"],
        base_pred,
        "Day 1 TF-IDF Baseline (0.70) Rupee-Cost Matrix (Rs)",
        ROOT / "docs" / "rupee_cost_matrix_baseline.png",
    )


if __name__ == "__main__":
    main()
