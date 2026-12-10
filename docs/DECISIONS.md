# Decision log

Write each decision on the day you take it, with the numbers that decided it. Each entry follows PROVE, the framework to do from the brief (our construction): which split the numbers came from, what the reference was, the one change, where it was verified, and what you decided.

## Index

- **DEC-001:** Baseline operating threshold selection (`val.csv`, Day 1)
- **DEC-002:** Drop every copy of a text that carries two different intents (1 text, 2 rows). Chaitanya (DE), 8 Dec
- **DEC-003:** Drop the 22 training texts that also appear in the frozen test; leave validation unchanged. Chaitanya (DE), 9 Dec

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

## DEC-002: Drop every copy of a text that carries two different intents (Day 1)

- **Date and owner:** Tue 8 Dec, Chaitanya (DE). **Reviewed by:** <teammate>, in pull request <#n>.
- **P, Partition:** Banking77 train as downloaded by `client/build_data.py` (checksums matched), before the split. Texts compared after `normalize()` in `src/data.py` (lower-case, anything not a-z or 0-9 becomes a space, spaces squeezed), the same rule as `norm()` in `client/accept.py`.
- **R, Reference first:** keep every row: 10,003 rows, 9,972 unique texts, 31 repeat rows, and **1 text with two intents** (`drop_conflicts()` in `src/data.py`).
- **O, One change:** drop both rows of the conflicting text: "Has my top up gone through?" (`pending_top_up`) and "Has my top-up gone through?" (`top_up_reverted`). 10,001 rows remain.
- **V, Verified where we did not tune:** both rows are in TOPUPS, so no queue loses a meaningful share. `python client/accept.py leaks --train data/splits/train.csv --val data/splits/val.csv` still passes.
- **Alternatives eliminated:**
  - Keep the first copy: the order of the file would decide the label.
  - Keep both: the model trains on a contradiction, and the text could land on both sides of the split.
  - Relabel by hand: we cannot tell which intent the writer meant.
- **E, Explain and record:** drop both. This costs 2 of 10,003 rows (0.02%) and removes the only label contradiction in the data.
- **What would change this decision:** a later audit that finds many more conflicts in one queue. That would point to a labelling problem that needs a change request, not a drop.

## DEC-003: Drop the 22 training texts that also appear in the frozen test (Day 2)

- **Date and owner:** Wed 9 Dec, Chaitanya (DE). **Reviewed by:** <teammate>, in pull request <#n>.
- **P, Partition:** training split v1, `data/splits/train.csv` at commit `f4baa0b` (8,507 rows). Validation was not touched: `data/splits/val.csv` is unchanged since `f4baa0b` (1,594 rows: 1,494 Banking77 plus 100 out of scope).
- **R, Reference first:** `accept.py leaks` on the `f4baa0b` split reports "Training texts that also appear in the frozen test: **22**". By queue: TOPUPS 12, CARDS 4, ACCOUNT 2, FRAUD 1, CASH 1, CHARGES 1, TRANSFERS 1. In 21 of them the training queue matches the frozen-test queue. The exception is "I need to update my address.", which is ACCOUNT in training but OUT_OF_SCOPE in the frozen test.
- **O, One change:** drop those 22 rows from training only (`build_split()` in `src/data.py`, commit `00627d8`). Training goes from 8,507 to 8,485 rows.
- **V, Verified where we did not tune:** `accept.py leaks` now reports 0 training texts in the frozen test, 0 validation rows in training, 0 field A rows in training, and "Leak check passed". Validation ids and texts are unchanged, so every validation number before and after is comparable.
- **Alternatives eliminated:**
  - Keep the 22: the frozen numbers would be scored partly on sentences the model has memorised, and the address message would teach it to auto-route a message the bank counts as out of scope.
  - Drop them from the frozen test: the frozen test is the client's file and must not change.
  - Rebuild the whole split with a new seed: validation would change after the Stage 2 gate, and every result scored on it would have to be redone.
- **E, Explain and record:** drop from training. This removes 22 of 8,507 rows (0.26%), and the largest share comes out of TOPUPS (12 rows).
- **Timing note:** `train.csv` changed on 9 Dec, after the Stage 2 gate (8 Dec). Validation did not change. If the TA rules that training must stay as committed at the gate, restore `train.csv` from `f4baa0b` and open a new entry. Do not edit this one.
- **What would change this decision:** that TA ruling.
