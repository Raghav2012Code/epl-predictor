# Venue goal corrections: served-path measurement (issue #63)

## Question

Should serving consume the per-venue goal corrections fitted on each fold's
calibration slice (issue #62) instead of the two global corrections?

The structural gap: `models/tuning.json` (the joint receipt written by
`tune_joint`) does not fit or record venue corrections. They live per fold in
`models/evaluation_receipt.json`, under
`models.<name>.calibration.folds[].goal_corrections`.

## What was measured

The candidate served the corrections the model had just fitted on the fold's
calibration slice — the same values the evaluation receipt records — and
applied them to the evaluation slice's expected goals. The archived report is
`models/experiments/venue-corrections-served/report.md` (gitignored, regenerate
with the command below).

```powershell
.venv\Scripts\python.exe -m src.experiments run --name "venue corrections served" --offline
```

Protocol: data snapshot `sha256:6bf2418c51910b879f7ca7f28651b59d4fad59c59b49befd4b9c008025efe8a2`,
split 2024-01-01, 3 rolling-origin folds, 473 evaluation rows, 471 calibration
rows, percentile bootstrap 2000 paired resamples, seed 42, alpha 0.05. Delta
convention is candidate - incumbent.

| Model | RPS delta | RPS interval | Log-loss delta | Log-loss interval | Accuracy delta |
| :--- | ---: | :--- | ---: | :--- | ---: |
| Random Forest | -0.000146 | [-0.000337, +0.000045] | -0.000532 | [-0.001128, +0.000051] | -0.002114 |
| Stacked | -0.000000 | [-0.000000, -0.000000] | -0.000000 | [-0.000000, +0.000000] | +0.000000 |
| XGBoost | -0.000129 | [-0.000345, +0.000090] | -0.000517 | [-0.001171, +0.000135] | -0.002114 |

Per-outcome recall change (Away / Draw / Home):

| Model | Away | Draw | Home |
| :--- | ---: | ---: | ---: |
| Random Forest | +0.0000 | +0.0000 | -0.0050 |
| Stacked | +0.0000 | +0.0000 | +0.0000 |
| XGBoost | +0.0000 | -0.0083 | +0.0000 |

Verdicts: `INCONCLUSIVE` for all three models.

## Decision

**Not shipped.** Every pooled RPS interval includes zero, so the acceptance
rule (RPS interval must exclude zero, with the log-loss guardrail holding) is
not met. The serving change was reverted; the harness output above is the
negative result.

The null effect is the expected one, not a surprise:

- Each fold's calibration slice holds roughly eight home matches per venue, so
  the corrections are shrunk 29% toward the global value with 20 pseudo-matches
  and several raw ratios pin against the 0.8/1.25 clip bounds.
- Corrections reach only the hg/ag-Poisson source of the tree models, and that
  source carries about a quarter of the blend weight. Production is the Stacked
  ensemble, whose outcome path consumes member probabilities through the
  meta-learner, so venue goal corrections cannot move its RPS at all (the
  Stacked row is exactly zero).

## Where serving would read them

Had the gate accepted, serving would read the corrections from
`models/evaluation_receipt.json` (the latest fold's `goal_corrections`), not
from the joint receipt. The joint receipt does not fit them, and
`models/tuning.json` is a generated artifact: adding venue fitting to
`tune_joint` would rewrite that committed file and turn a one-commit serving
change into a tuning re-fit. The evaluation receipt already carries the values
with their derivation (`rows`, raw ratio, shrink weight, global pair), so
serving can read one copy from one artifact.

This decision does not ship; it only records which path was chosen and why.
