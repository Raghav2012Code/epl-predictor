"""One-change experiment harness: receipt diffing and isolated experiment runs.

An experiment is one named configuration change measured against an incumbent
receipt. ``diff_receipts`` is pure: it refuses incomparable artifacts, aligns
the recorded evaluation rows, and reports paired bootstrap intervals for the
metric deltas. ``run_experiment`` applies a config overlay, trains into its own
directory, and leaves every serving artifact untouched.

Delta convention: ``candidate - incumbent``. Lower is better for RPS and log
loss; accuracy is diagnostic, never the deciding vote.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import yaml

from src.config import override_config
from src.receipt import (
    RECEIPT_SCHEMA_VERSION,
    bootstrap_interval,
    load_receipt,
    row_log_loss,
    row_rps,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INCUMBENT = os.path.join(BASE_DIR, "models", "evaluation_receipt.json")
EXPERIMENTS_DIR = os.path.join(BASE_DIR, "models", "experiments")

OUTCOMES: Tuple[str, ...] = ("Away", "Draw", "Home")
METRICS: Tuple[str, ...] = ("rps", "log_loss", "accuracy")
METRIC_LABELS = {"rps": "RPS", "log_loss": "Log loss", "accuracy": "Accuracy"}
LOG_LOSS_GUARDRAIL = 0.005

# Fields that must match for two receipts' compared numbers to mean the same
# thing: same split, same folds, same resampling protocol.
COMPARABLE_METHOD_FIELDS: Tuple[str, ...] = (
    "split_date",
    "n_folds",
    "bootstrap_resamples",
    "bootstrap_seed",
    "ci_level",
    "rounding_decimals",
    "pooling",
    "interval",
)


class ReceiptDiffError(ValueError):
    """Raised when two receipts cannot be compared honestly."""


def _row_key(row: Dict[str, Any]) -> Tuple[int, str, str, str]:
    return (
        int(row["fold"]),
        str(row["date"]),
        str(row["home_team"]),
        str(row["away_team"]),
    )


def _fold_signature(fold: Dict[str, Any]) -> Tuple[Any, ...]:
    return (
        fold.get("validation_start"),
        fold.get("validation_end"),
        fold.get("train_rows"),
        fold.get("validation_rows"),
        fold.get("calibration_rows"),
        fold.get("evaluation_rows"),
    )


def assert_comparable(incumbent: Dict[str, Any], candidate: Dict[str, Any]) -> None:
    """Refuses receipts whose deltas would not be attributable to the change."""
    for label, receipt in (("incumbent", incumbent), ("candidate", candidate)):
        if receipt.get("schema_version") != RECEIPT_SCHEMA_VERSION:
            raise ReceiptDiffError(
                f"{label}: unsupported schema_version {receipt.get('schema_version')!r}; "
                f"expected {RECEIPT_SCHEMA_VERSION}. Regenerate the artifact."
            )

    if incumbent.get("data_fingerprint") != candidate.get("data_fingerprint"):
        raise ReceiptDiffError(
            "Receipts are not comparable: different data snapshots "
            f"({incumbent.get('data_fingerprint')!r} vs {candidate.get('data_fingerprint')!r})."
        )

    method_a = incumbent.get("method") or {}
    method_b = candidate.get("method") or {}
    for field in COMPARABLE_METHOD_FIELDS:
        if method_a.get(field) != method_b.get(field):
            raise ReceiptDiffError(
                f"Receipts are not comparable: different method.{field} "
                f"({method_a.get(field)!r} vs {method_b.get(field)!r})."
            )

    population_a = incumbent.get("population") or {}
    population_b = candidate.get("population") or {}
    for field in ("n_validation_rows", "n_calibration_rows", "n_evaluation_rows"):
        if population_a.get(field) != population_b.get(field):
            raise ReceiptDiffError(
                f"Receipts are not comparable: different population.{field} "
                f"({population_a.get(field)!r} vs {population_b.get(field)!r})."
            )
    folds_a = [_fold_signature(fold) for fold in population_a.get("folds") or []]
    folds_b = [_fold_signature(fold) for fold in population_b.get("folds") or []]
    if folds_a != folds_b:
        raise ReceiptDiffError(
            "Receipts are not comparable: different fold boundaries "
            f"({folds_a!r} vs {folds_b!r})."
        )

    models_a = sorted((incumbent.get("models") or {}).keys())
    models_b = sorted((candidate.get("models") or {}).keys())
    if models_a != models_b:
        raise ReceiptDiffError(
            f"Receipts are not comparable: different model sets ({models_a} vs {models_b})."
        )

    definitions_a = (incumbent.get("diagnostics") or {}).get("definitions")
    definitions_b = (candidate.get("diagnostics") or {}).get("definitions")
    if definitions_a != definitions_b:
        raise ReceiptDiffError(
            "Receipts are not comparable: different diagnostics definitions "
            "(shape threshold or calibration bins changed)."
        )


def _align_rows(
    incumbent_rows: Sequence[Dict[str, Any]],
    candidate_rows: Sequence[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Returns both row lists in the incumbent's order, joined on match keys."""
    incumbent = list(incumbent_rows)
    candidate = list(candidate_rows)
    keys = [_row_key(row) for row in incumbent]
    candidate_by_key = {_row_key(row): row for row in candidate}
    if len(set(keys)) != len(keys):
        raise ReceiptDiffError("Incumbent receipt repeats an evaluation match key.")
    if len(candidate_by_key) != len(candidate):
        raise ReceiptDiffError("Candidate receipt repeats an evaluation match key.")
    if set(keys) != set(candidate_by_key):
        missing = sorted(set(keys) - set(candidate_by_key))[:3]
        extra = sorted(set(candidate_by_key) - set(keys))[:3]
        raise ReceiptDiffError(
            "Receipts are not comparable: different evaluation rows "
            f"(missing {missing}, unexpected {extra})."
        )
    return incumbent, [candidate_by_key[key] for key in keys]


def _row_losses(rows: Sequence[Dict[str, Any]], model: str) -> Dict[str, np.ndarray]:
    probas = np.array([row["probas"][model] for row in rows], dtype=float)
    actual = np.array([row["actual"] for row in rows], dtype=int)
    predicted = np.array([row["predicted"][model] for row in rows], dtype=int)
    return {
        "rps": row_rps(probas, actual),
        "log_loss": row_log_loss(probas, actual),
        "accuracy": (predicted == actual).astype(float),
    }


def verdict_for(
    rps_delta: float,
    rps_ci: Sequence[float],
    log_loss_delta: float,
    accuracy_delta: float,
) -> str:
    """Applies the programme's decision rule to one model's deltas."""
    if rps_delta == 0.0 and log_loss_delta == 0.0 and accuracy_delta == 0.0:
        return "NO CHANGE"
    low, high = float(rps_ci[0]), float(rps_ci[1])
    if rps_delta < 0.0:
        if high < 0.0:
            if log_loss_delta > LOG_LOSS_GUARDRAIL:
                return "REJECT (log-loss guardrail)"
            return "ACCEPT"
        return "INCONCLUSIVE"
    return "REJECT"


def _round(value: float) -> float:
    return round(float(value), 6)


def _best_pooled_model(receipt: Dict[str, Any]) -> str:
    """Documented tie-break: RPS, then log loss, accuracy, goal MAE."""
    pooled = {name: entry["pooled"] for name, entry in receipt["models"].items()}
    return min(
        pooled,
        key=lambda name: (
            pooled[name]["rps"],
            pooled[name]["log_loss"],
            -pooled[name]["accuracy"],
            pooled[name]["avg_goal_mae"],
        ),
    )


def _diagnostics_delta(
    incumbent: Dict[str, Any], candidate: Dict[str, Any], model: str
) -> Dict[str, Any]:
    before = incumbent["diagnostics"]["models"][model]
    after = candidate["diagnostics"]["models"][model]
    return {
        "macro_ece": _round(after["calibration"]["macro_ece"] - before["calibration"]["macro_ece"]),
        "recall": {
            label: _round(after["overall"]["recall"][label] - before["overall"]["recall"][label])
            for label in OUTCOMES
        },
        "predicted_share": {
            label: _round(
                after["overall"]["predicted_share"][label]
                - before["overall"]["predicted_share"][label]
            )
            for label in OUTCOMES
        },
        "observed_share": {
            label: _round(
                after["overall"]["observed_share"][label]
                - before["overall"]["observed_share"][label]
            )
            for label in OUTCOMES
        },
    }


def diff_receipts(
    incumbent: Dict[str, Any],
    candidate: Dict[str, Any],
    name: str,
    incumbent_path: Optional[str] = None,
    candidate_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Computes the comparable delta report for one named change."""
    assert_comparable(incumbent, candidate)
    inc_rows, cand_rows = _align_rows(incumbent["rows"], candidate["rows"])

    method = incumbent["method"]
    n_rows = len(inc_rows)
    if n_rows == 0:
        raise ReceiptDiffError("Receipt has no evaluation rows to compare.")
    generator = np.random.default_rng(int(method["bootstrap_seed"]))
    indices = generator.integers(
        0, n_rows, size=(int(method["bootstrap_resamples"]), n_rows), dtype=np.int64
    )
    ci_level = float(method["ci_level"])

    models: Dict[str, Any] = {}
    for model in sorted(incumbent["models"]):
        inc_losses = _row_losses(inc_rows, model)
        cand_losses = _row_losses(cand_rows, model)
        delta = {
            metric: float(cand_losses[metric].mean() - inc_losses[metric].mean())
            for metric in METRICS
        }
        delta_ci = {
            metric: bootstrap_interval(
                cand_losses[metric] - inc_losses[metric], indices, ci_level
            )
            for metric in METRICS
        }
        models[model] = {
            "pooled": {
                "incumbent": {
                    metric: _round(incumbent["models"][model]["pooled"][metric])
                    for metric in METRICS
                },
                "candidate": {
                    metric: _round(candidate["models"][model]["pooled"][metric])
                    for metric in METRICS
                },
            },
            "delta": {metric: _round(delta[metric]) for metric in METRICS},
            "delta_ci": delta_ci,
            "verdict": verdict_for(
                delta["rps"], delta_ci["rps"], delta["log_loss"], delta["accuracy"]
            ),
            "diagnostics_delta": _diagnostics_delta(incumbent, candidate, model),
        }

    return {
        "name": str(name),
        "incumbent": incumbent_path,
        "candidate": candidate_path,
        "data_fingerprint": incumbent["data_fingerprint"],
        "split_date": method.get("split_date"),
        "population": {
            "n_evaluation_rows": incumbent["population"]["n_evaluation_rows"],
            "n_calibration_rows": incumbent["population"]["n_calibration_rows"],
            "folds": incumbent["population"]["folds"],
        },
        "method": {
            "bootstrap_resamples": method.get("bootstrap_resamples"),
            "bootstrap_seed": method.get("bootstrap_seed"),
            "ci_level": method.get("ci_level"),
        },
        "production": {
            "incumbent": _best_pooled_model(incumbent),
            "candidate": _best_pooled_model(candidate),
        },
        "models": models,
    }


def _signed(value: float, digits: int = 4) -> str:
    return f"{float(value):+.{digits}f}"


def _interval_text(interval: Sequence[float]) -> str:
    return f"[{float(interval[0]):+.4f}, {float(interval[1]):+.4f}]"


def render_report(diff: Dict[str, Any]) -> str:
    """Renders the Markdown delta report (deterministic for identical diffs)."""
    method = diff["method"]
    alpha = 1.0 - float(method["ci_level"])
    lines = [
        f"# Experiment: {diff['name']}",
        "",
        f"- Data snapshot: `{diff['data_fingerprint']}` (identical on both sides)",
        f"- Split date: {diff['split_date']} | folds: {len(diff['population']['folds'])}"
        f" | evaluation rows: {diff['population']['n_evaluation_rows']}"
        f" | calibration rows: {diff['population']['n_calibration_rows']}",
        f"- Intervals: percentile bootstrap, {method['bootstrap_resamples']} paired resamples,"
        f" seed {method['bootstrap_seed']}, alpha {alpha:g}",
        "- Delta convention: candidate - incumbent; lower is better for RPS and log loss",
        f"- Best pooled model: incumbent {diff['production']['incumbent']}"
        f" | candidate {diff['production']['candidate']}",
        "",
        "## Pooled metrics",
        "",
        "| Model | Metric | Incumbent | Candidate | Delta | CI |",
        "| :--- | :--- | ---: | ---: | ---: | :--- |",
    ]
    for model, entry in diff["models"].items():
        for metric in METRICS:
            lines.append(
                "| {model} | {label} | {inc:.4f} | {cand:.4f} | {delta:+.4f} | {interval} |".format(
                    model=model,
                    label=METRIC_LABELS[metric],
                    inc=entry["pooled"]["incumbent"][metric],
                    cand=entry["pooled"]["candidate"][metric],
                    delta=entry["delta"][metric],
                    interval=_interval_text(entry["delta_ci"][metric]),
                )
            )

    lines += [
        "",
        "## Verdicts",
        "",
        "Decision rule: RPS must improve with a CI excluding zero and log loss must not"
        f" regress by more than {LOG_LOSS_GUARDRAIL}; accuracy is diagnostic.",
        "",
        "| Model | Verdict |",
        "| :--- | :--- |",
    ]
    for model, entry in diff["models"].items():
        lines.append(f"| {model} | {entry['verdict']} |")

    lines += [
        "",
        "## Diagnostics (point differences, no interval)",
        "",
        "| Model | Macro ECE | Away recall | Draw recall | Home recall |"
        " Away share | Draw share | Home share |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for model, entry in diff["models"].items():
        diagnostics = entry["diagnostics_delta"]
        recall = diagnostics["recall"]
        shares = diagnostics["predicted_share"]
        lines.append(
            "| {model} | {ece:+.4f} | {away_r:+.4f} | {draw_r:+.4f} | {home_r:+.4f}"
            " | {away_s:+.4f} | {draw_s:+.4f} | {home_s:+.4f} |".format(
                model=model,
                ece=diagnostics["macro_ece"],
                away_r=recall["Away"],
                draw_r=recall["Draw"],
                home_r=recall["Home"],
                away_s=shares["Away"],
                draw_s=shares["Draw"],
                home_s=shares["Home"],
            )
        )
    lines.append("")
    return "\n".join(lines)


def _slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", str(name).strip().lower()).strip("-")
    if not slug:
        raise ValueError(f"Experiment name {name!r} produces an empty slug.")
    return slug


def _parse_overrides(pairs: Sequence[str]) -> Dict[str, Any]:
    overrides: Dict[str, Any] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"Override {pair!r} must be key=value.")
        key, raw = pair.split("=", 1)
        key = key.strip()
        if "." not in key:
            raise ValueError(f"Override {pair!r} must use a dotted config path.")
        overrides[key] = yaml.safe_load(raw)
    return overrides


def run_experiment(
    name: str,
    overrides: Dict[str, Any],
    *,
    incumbent_path: str = DEFAULT_INCUMBENT,
    force: bool = False,
    offline: bool = False,
) -> Dict[str, Any]:
    """Runs one named change in isolation and archives its report."""
    from src.pipeline import PremierLeaguePredictionPipeline

    slug = _slug(name)
    output_dir = os.path.join(EXPERIMENTS_DIR, slug)
    report_path = os.path.join(output_dir, "report.md")
    if os.path.exists(report_path) and not force:
        raise FileExistsError(
            f"Experiment {slug!r} already exists at {report_path}. "
            "Use --force to replace it, or pick a new name."
        )
    os.makedirs(output_dir, exist_ok=True)
    if offline:
        os.environ["EPL_OFFLINE"] = "1"

    with override_config(dict(overrides)):
        pipeline = PremierLeaguePredictionPipeline()
        pipeline.prepare_data()
        pipeline.train_and_evaluate(receipt_dir=output_dir)

    candidate_path = os.path.join(output_dir, "evaluation_receipt.json")
    incumbent = load_receipt(incumbent_path)
    candidate = load_receipt(candidate_path)
    diff = diff_receipts(
        incumbent,
        candidate,
        name,
        incumbent_path=incumbent_path,
        candidate_path=candidate_path,
    )
    os.makedirs(output_dir, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write(render_report(diff))
    with open(os.path.join(output_dir, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(diff, handle, indent=2)
    return diff


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.experiments",
        description="Compare evaluation receipts for one named change.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    diff_parser = subparsers.add_parser("diff", help="diff two archived receipts")
    diff_parser.add_argument("--name", required=True, help="the change being measured")
    diff_parser.add_argument("--incumbent", default=DEFAULT_INCUMBENT)
    diff_parser.add_argument("--candidate", required=True)
    diff_parser.add_argument("--json", dest="json_path", default=None)

    run_parser = subparsers.add_parser("run", help="run one config change and diff it")
    run_parser.add_argument("--name", required=True, help="the change being measured")
    run_parser.add_argument(
        "--set",
        dest="overrides",
        action="append",
        default=[],
        metavar="PATH=VALUE",
        help="dotted config override, repeatable (all keys belong to one change)",
    )
    run_parser.add_argument("--incumbent", default=DEFAULT_INCUMBENT)
    run_parser.add_argument("--offline", action="store_true")
    run_parser.add_argument("--force", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.command == "diff":
            incumbent = load_receipt(args.incumbent)
            candidate = load_receipt(args.candidate)
            diff = diff_receipts(
                incumbent,
                candidate,
                args.name,
                incumbent_path=args.incumbent,
                candidate_path=args.candidate,
            )
            report = render_report(diff)
            print(report)
            if args.json_path:
                with open(args.json_path, "w", encoding="utf-8") as handle:
                    json.dump(diff, handle, indent=2)
            return 0

        diff = run_experiment(
            args.name,
            _parse_overrides(args.overrides),
            incumbent_path=args.incumbent,
            force=args.force,
            offline=args.offline,
        )
        print(render_report(diff))
        print(f"Archived report: {os.path.join(EXPERIMENTS_DIR, _slug(args.name), 'report.md')}")
        return 0
    except (ReceiptDiffError, ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
