# Who did what

Marks are individual. Each member's marks rest on that member's own commits, reviews, answers and chapter in the main video. A member whose contribution is thin can score lower than the team. This file is the map that points to that evidence; the evidence itself is the git history.

## Rules every member follows

1. Commit under your own GitHub account, with the name and email of that account.
2. Every change lands through a pull request reviewed by a named teammate. Nobody merges their own pull request.
3. Work done in a pair carries a `Co-authored-by:` line in the commit message for the second person.
4. Every member has a chapter in the main video and explains their own part in it.
5. Any member may be asked about any part of the project, so read every pull request your team merges.

## Roles

| Role | Owns in code | Owns as a decision |
|---|---|---|
| Data and Evaluation Owner | `src/data.py`, the split, the leak check, the final frozen-test runs | What counts as a fair test |
| Baseline and Operating-Point Owner | `src/baseline.py`, the trade-off chart | The threshold and any fraud rule |
| Neural Model Owner | `src/neural.py`, the loss log and curve | The stopping rule and the model choice |
| Product and Field Owner | `src/predict.py`, field sample B scoring, the cost chart, `docs/PRD.md` | Whether to ship, in the client's money |

## Members

### Member 1 — Data & Evaluation Owner (DE)

| Field | Entry |
|---|---|
| Role | Data and Evaluation Owner (DE) |
| Files I own | `src/data.py`, `data/splits/train.csv`, `data/splits/val.csv`, `docs/DATA_AUDIT.md` |
| Pull requests I authored | #1 (Day 1 split & audit) |
| Pull requests I reviewed | #6 (NM neural sanity check) |
| Decisions I own | Fair test & leak-free split (seed=42) |
| The one number I will defend, and its file | 0 validation/train/frozen overlaps (`client/accept.py leaks`) |
| My chapter in the main video (start time) | Chapter 2 (TBD on Day 2) |

### Member 2 — Baseline & Operating-Point Owner (BO)

| Field | Entry |
|---|---|
| Role | Baseline and Operating-Point Owner (BO) |
| Files I own | `src/keyword_router.py`, `src/baseline.py`, `src/chart.py`, `docs/threshold_tradeoff.png` |
| Pull requests I authored | #3, #5 (Day 1 keyword router, baseline & chart) |
| Pull requests I reviewed | #2 (PF PRD) |
| Decisions I own | DEC-001 (Baseline operating point) |
| The one number I will defend, and its file | Rs 5,442 / 1,000 at threshold 0.70 (`results/val/baseline_sweep.csv`) |
| My chapter in the main video (start time) | Chapter 3 (TBD on Day 2) |

### Member 3 — Neural Model Owner (NM)

| Field | Entry |
|---|---|
| Role | Neural Model Owner (NM) |
| Files I own | `src/neural.py`, `models/vocab_sanity.json` |
| Pull requests I authored | #6 (Day 1 PyTorch pipeline & 100-msg sanity check) |
| Pull requests I reviewed | #1 (DE data split & audit) |
| Decisions I own | Stopping rule & PyTorch architecture |
| The one number I will defend, and its file | 0.0118 loss / 100% acc on 100-msg overfit (`src/neural.py --sanity-check`) |
| My chapter in the main video (start time) | Chapter 4 (TBD on Day 2) |

### Member 4 — Product & Field Owner (PF)

| Field | Entry |
|---|---|
| Role | Product and Field Owner (PF) |
| Files I own | `docs/PRD.md`, `src/predict.py`, `docs/DECISIONS.md` |
| Pull requests I authored | #2, #7 (Day 1 PRD, `src/predict.py`, DEC-001) |
| Pull requests I reviewed | #3, #5 (BO keyword & baseline) |
| Decisions I own | Ship/no-ship in client's money |
| The one number I will defend, and its file | Rs 54,401 -> Rs 6,584 / 1,000 (`results/val/keyword.json` vs `baseline.json`) |
| My chapter in the main video (start time) | Chapters 1, 5, 6 (TBD on Day 2) |
