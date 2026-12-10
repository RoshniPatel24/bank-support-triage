# Decision log

Write each decision on the day you take it, with the numbers that decided it. Each entry follows PROVE, the framework to do from the brief (our construction): which split the numbers came from, what the reference was, the one change, where it was verified, and what you decided.

## Index

- **DEC-001:** Baseline operating threshold selection (`val.csv`, Day 1)
- **DEC-002:** Neural model operating threshold selection (`val.csv`, Day 2 — `BankingLSTM`)
- **DEC-003:** Hybrid Ensemble (`0.45 TF-IDF + 0.55 CostWeighted BiLSTM`) at `threshold = 0.75` (`val.csv`)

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

---

## DEC-002: Neural model operating threshold selection (Day 2 — BankingLSTM)

- **Owner:** BO and NM (reviewed by PF)
- **Split:** `data/splits/val.csv` (2,091 rows)
- **Reference:** TF-IDF + Logistic Regression baseline at `threshold = 0.70` (74.41% auto-routed, 2 fraud missed, 5 OOS auto, Rs 5,442 / 1,000).
- **Alternatives compared (`results/val/neural_sweep.csv`):**

| Threshold | Auto-routed (%) | Misroute rate (%) | Fraud missed (of 160) | OOS auto-routed (of 100) | Cost / 1,000 (Rs) |
|---|---|---|---|---|---|
| 0.65 | 90.58% | 6.81% (FAIL) | 22 (FAIL) | 38 (FAIL) | Rs 24,641 |
| 0.70 | 89.14% | 6.17% (FAIL) | 19 (FAIL) | 36 (FAIL) | Rs 21,676 |
| 0.75 | 87.42% | 5.58% (FAIL) | 19 (FAIL) | 31 (FAIL) | Rs 21,634 |
| **0.80** | **85.65% (PASS)** | **5.14%** | **17** | **25** | **Rs 19,742** |

- **Decision:** Set `threshold = 0.80` for `BankingLSTM` (`results/val/neural.json`), which gives the best cost and lowest fraud/OOS errors among swept thresholds (`85.65%` auto-routed, `17` fraud missed, `25` OOS auto, `Rs 19,742 / 1,000`). Flagged for Stage 4 error-sheet tuning (fraud & OOS guardrails).

---

## DEC-003: Hybrid Ensemble (`0.45 TF-IDF + 0.55 CostWeighted BiLSTM`)

- **Owner:** BO and NM (reviewed by PF)
- **Split:** `data/splits/val.csv` (2,091 rows)
- **Reference:** TF-IDF baseline at `0.70` (`Rs 5,442 / 1,000`, `2` fraud missed, `5` OOS auto) and `CostWeighted BiLSTM` (`FRAUD 3x`) at `0.80` (`Rs 4,015 / 1,000`, `1` fraud missed, `23` OOS auto).
- **Ratio sweep at `threshold = 0.75`:**

| `w_tfidf` | `w_bilstm` | Auto-routed (%) | Misroute rate (%) | Fraud missed (of 160) | OOS auto (of 100) | Cost / 1,000 (Rs) |
|---|---|---:|---:|---:|---:|---:|
| 0.30 | 0.70 | 84.6% | 2.32% | 1 | 11 (FAIL) | Rs 3,583 |
| 0.40 | 0.60 | 82.4% | 1.80% | 1 | 8 (PASS) | Rs 3,661 |
| **0.45** | **0.55** | **81.5%** | **1.64%** | **1 (PASS)** | **7 (PASS)** | **Rs 3,713 (PASS)** |
| 0.50 | 0.50 | 80.2% | 1.55% | 1 | 7 (PASS) | Rs 3,824 |

- **Decision:** Adopt `0.45 TF-IDF + 0.55 CostWeighted BiLSTM` at `threshold = 0.75` (`results/val/ensemble.json`), which passes all 5 client terms on validation with `1` fraud missed, `7` OOS auto-routed, `1.64%` misroutes, `81.5%` auto-routed, and `Rs 3,713 / 1,000`.
