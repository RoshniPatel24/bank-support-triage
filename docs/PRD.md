# Product requirements: support inbox triage for the bank

| Owner | Reviewed by | Version and date | Pull request |
|---|---|---|---|
| Product and Field Owner (PF) | DE, BO | v1, Day 1 | #2 |

## T: Task. The problem in the client's money

Today the bank spends Rs 12,000 per 1,000 messages to have human triage agents read and route every incoming support message (Rs 12 per message; all business figures are invented for teaching). Each misrouted message costs Rs 40 to re-route, and each fraud message sent to a non-fraud queue adds Rs 2,000 in delay risk. Our system decides for every incoming message whether to auto-route it to one of the seven queues or hand it to `HUMAN`.

**Users and their journey.** The customer sends a message; the triage system scores it; confident banking messages go directly to one of the seven queues (`FRAUD` desk acts within minutes, or `CARDS`, `CHARGES`, `TRANSFERS`, `TOPUPS`, `ACCOUNT`, `CASH`); low-confidence, empty, or out-of-scope messages go to a human triage agent (`HUMAN`), overseen by the operations lead.

```mermaid
flowchart LR
  A[Customer sends message] --> B{Empty or nonsense?}
  B -- Yes --> H[Hand to HUMAN agent]
  B -- No --> C{Confidence >= threshold?}
  C -- Yes --> D[Route to predicted queue]
  C -- No --> H
```

## R: Risk. What each wrong call costs

| Wrong call | Who is hurt, and how | Cost in the client's model | Cost the model leaves out |
|---|---|---|---|
| Fraud message routed to a non-fraud queue | Customer loses money; fraud desk acts late | Rs 2,040 (Rs 2,000 + Rs 40) | Regulatory penalty and customer churn |
| Misroute between two ordinary queues | Customer waits longer; queue agent re-routes | Rs 40 | Agent frustration and SLA breach |
| Out-of-scope message auto-routed | Queue agent wastes time on non-banking text | Rs 40 | Pollutes queue metrics |
| Clear banking message handed to a person | Operations pays manual triage cost | Rs 12 | Missed automation savings |

## I: Inputs. What you have and what you lack

- **Training & validation:** Banking77 (10,003 UK/EU retail banking messages mapped to 7 queues via `client/intent_to_queue.csv`) plus CLINC150 out-of-scope messages (`oos_train.csv`, `oos_val.csv`).
- **Biggest weakness for an Indian bank:** Lacks Indian payment systems (`UPI`, `IMPS`, `NEFT`, `IFSC`, `RuPay`), `Rs`/`INR` currency phrasing, and Hinglish.
- **How Field Sample B tests it:** Outside writers produce realistic Indian banking and out-of-scope messages, double-labelled and checked with `client/accept.py agree`.

## Scope and non-goals

- **In scope:** Single-message triage CLI (`src/predict.py`), keyword router, TF-IDF + logistic regression baseline, PyTorch classifier, validation & field evaluation.
- **Not in scope this week:** Multi-turn conversation memory, live Freshdesk API webhook integration, or automated card blocking.

## Success measures linked to the client terms

| Client term | How we measure it | Our target on validation, with margin | Evidence file |
|---|---|---|---|
| Fraud messages auto-routed to a wrong queue | `client/accept.py` | At most 2 of 160 (stricter than 4/240) | `results/val/baseline.json` |
| Out-of-scope messages auto-routed | `client/accept.py` | At most 8 of 100 (margin below 10/100) | `results/val/baseline.json` |
| Misroutes among auto-routed messages | `client/accept.py` | Below 2.5% (margin below 3%) | `results/val/baseline.json` |
| Messages auto-routed | `client/accept.py` | At least 72% (margin above 70%) | `results/val/baseline.json` |
| Cost per 1,000 messages | `client/accept.py` | Below Rs 10,000 (margin below Rs 12,000) | `results/val/baseline.json` |

Our validation targets include a safety margin because frozen test and Indian field messages will have distribution shift.

## A: Alternatives. Eliminated one at a time, with a number

| Option | What it is | Evidence for | Evidence against | The deciding number | Verdict and date |
|---|---|---|---|---|---|
| Keyword router | `client/keyword_rules.csv` | Zero training, 2/100 OOS auto | 47/160 fraud missed, 21.3% misroutes | Rs 54,401 / 1,000 | Eliminated, Day 1 |
| TF-IDF + LogReg (thr=0.55) | Linear baseline | 85.0% auto-routed | 4/160 fraud missed, 11/100 OOS auto | Rs 6,584 / 1,000 | Tuned in DEC-001 |
| PyTorch classifier | Neural model (`src/neural.py`) | Captures phrase semantics | Needs epoch tuning & stopping rule | Pending Stage 3 | In progress |

## G: Guardrails. When the system refuses and hands over

- Empty, whitespace-only, or non-alphanumeric/nonsense input → `HUMAN` (verified via `src/predict.py` unit test).
- Model confidence `< threshold` → `HUMAN`.

## E: Evidence that would change the decision

- Refuse to ship if fraud missed exceeds 4 of 240 on frozen test, or if cost per 1,000 exceeds Rs 12,000, or if Field Sample B misroute rate exceeds 10%.

## Risks to the project this week

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Data leakage between train and val | Medium | High | Deduplicate normalized text & run `accept.py leaks` | DE |
| Fraud messages missed at low threshold | High | High | Sweep thresholds & add fraud guardrail if needed | BO |
| Indian banking terms unseen in Banking77 | High | Medium | Collect & score Field Sample B early | PF |
