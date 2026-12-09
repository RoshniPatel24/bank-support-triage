"""
Regenerate threshold trade-off chart from saved sweep results (BO Owner).
Classic step-by-step script style without lambda functions.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def plot_tradeoff(sweep_csv, out_png):
    """Plot auto-routed share, misroute rate, and cost per 1,000 vs. threshold."""
    df = pd.read_csv(sweep_csv)

    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.plot(df["threshold"], df["auto_share"] * 100, marker="o", label="Auto-routed (%)")
    ax1.plot(df["threshold"], df["misroute_rate"] * 100, marker="s", label="Misroutes among auto (%)")
    ax1.set_xlabel("Confidence threshold")
    ax1.set_ylabel("Percentage (%)")
    ax1.axhline(70, linestyle="--", alpha=0.5, label="Min auto-routed (70%)")
    ax1.axhline(3, linestyle=":", alpha=0.5, label="Max misroute (3%)")
    ax1.legend(loc="upper left", fontsize=8)

    ax2 = ax1.twinx()
    ax2.plot(df["threshold"], df["cost_per_1000"], color="tab:red", marker="^", label="Cost / 1,000 (Rs)")
    ax2.set_ylabel("Cost per 1,000 messages (Rs)", color="tab:red")
    ax2.legend(loc="upper right", fontsize=8)

    plt.title("Baseline Threshold Trade-Off (Validation)")
    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_png, dpi=150)
    plt.close(fig)
    print("Saved chart to %s" % out_png)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sweep", type=Path, default=ROOT / "results" / "val" / "baseline_sweep.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "threshold_tradeoff.png")
    args = parser.parse_args()
    plot_tradeoff(args.sweep, args.out)
