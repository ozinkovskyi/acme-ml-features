# Model card: `churn_risk_30d`

## Intended use

Predict the probability that a user will not run any workflow in the next 30 days. Used by:
1. The "at-risk users" dashboard in `acme-admin-ui`
2. The lifecycle marketing system (separate service) for triggering retention emails

NOT used for:
- Account suspension / restriction decisions (that requires a different fairness review)
- Pricing decisions

## Features

| Feature | Coefficient (linear approx) | Why |
|---|---|---|
| `user_runs_last_7d` | -0.04 | Active users churn less |
| `user_pause_rate_last_30d` | +0.62 | Users hitting many paused-needs-approval flows are frustrated → churn risk |
| `user_distinct_workflows_last_90d` | -0.018 | Users with more breadth of usage are stickier |

Intercept: -1.85.

## Training data

Window: 2024-06-01 to 2025-12-31 (~18 months).
Positive class: users with 0 runs in 30d after the snapshot date.
Negative class: users with ≥ 1 run in 30d after the snapshot date.

Class balance: 18% positive (churned). Resampled to 30/70 for training.

## Eval metrics (held-out test set, 2026-01)

- AUC: 0.78
- Precision @ 0.7 cutoff: 0.62
- Recall @ 0.7 cutoff: 0.41

## Known biases / caveats

- Underestimates churn for users in their first 7 days (low feature signal). Lifecycle marketing has a separate rule-based system for new users.
- The `user_pause_rate_last_30d` feature is strongly correlated with workflow type — some workflows have intentional pauses. Could bias against users of approval-heavy workflows. Not yet quantified.

## Refresh schedule

Retrained weekly (Sundays 06:00 UTC) via a separate training repo. The serving container ships with a frozen model file; new models are deployed via PR after offline eval shows ≥ 1% AUC improvement.
