# Decision log

Write each decision on the day you take it, with the numbers that decided it. Each entry follows PROVE, the framework to do from the brief (our construction): which split the numbers came from, what the reference was, the one change, where it was verified, and what you decided.

## Index

- **DEC-001:** Baseline operating threshold selection (`val.csv`, Day 1)

---

## DEC-001: Baseline operating threshold selection (Day 1)

- **Owner:** BO (reviewed by PF)
- **Split:** `data/splits/val.csv` (2,091 rows)
- **Reference:** Client keyword router (`results/val/keyword.json`): 47/160 fraud missed, 21.3% misroutes, Rs 54,401 / 1,000.
- **Alternatives compared (`results/val/baseline_sweep.csv`):**

| Threshold | Auto-routed (%) | Misroute rate (%) | Fraud missed (of 160) | OOS auto-routed (of 100) | Cost / 1,000 (Rs) |
|---|---|---|---|---|---|
| 0.55 | 84.98% | 2.81% | 4 (FAIL) | 11 (FAIL) | Rs 6,584 |
| 0.60 | 81.73% | 1.87% | 3 (FAIL) | 8 (PASS) | Rs 5,674 |
| **0.70** | **74.41%** | **1.54%** | **2 (PASS)** | **5 (PASS)** | **Rs 5,442** |
| 0.75 | 69.20% (FAIL) | 1.31% | 2 (PASS) | 3 (PASS) | Rs 5,972 |

- **Decision:** Use `threshold = 0.70` for the TF-IDF + Logistic Regression baseline; it is the operating point in `results/val/baseline_sweep.csv` that passes all five client terms simultaneously on validation with the lowest cost (Rs 5,442 / 1,000).
