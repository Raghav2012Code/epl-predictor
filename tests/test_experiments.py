"""Contract tests for the one-change experiment harness (#61).

The committed evaluation receipt is the fixture: it is the incumbent every
experiment is measured against, so the harness is tested on the real shape.
"""

import copy

import pytest

from src.config import get_config, override_config
from src.experiments import (
    DEFAULT_INCUMBENT,
    ReceiptDiffError,
    diff_receipts,
    render_report,
    verdict_for,
)
from src.receipt import load_receipt


@pytest.fixture(scope="module")
def incumbent():
    return load_receipt(DEFAULT_INCUMBENT)


def _mutated(receipt, mutate):
    candidate = copy.deepcopy(receipt)
    mutate(candidate)
    return candidate


def test_noop_change_reports_zero_delta(incumbent):
    diff = diff_receipts(incumbent, copy.deepcopy(incumbent), "no-op")

    for entry in diff["models"].values():
        assert entry["delta"] == {"rps": 0.0, "log_loss": 0.0, "accuracy": 0.0}
        assert entry["verdict"] == "NO CHANGE"


def test_report_names_the_change_snapshot_and_intervals(incumbent):
    diff = diff_receipts(incumbent, copy.deepcopy(incumbent), "widen blend grid")
    report = render_report(diff)

    assert "# Experiment: widen blend grid" in report
    assert diff["data_fingerprint"] in report
    assert str(diff["method"]["bootstrap_resamples"]) in report
    assert "candidate - incumbent" in report


@pytest.mark.parametrize(
    "mutate, expected",
    [
        (lambda r: r.__setitem__("data_fingerprint", "sha256:other"), "data snapshots"),
        (lambda r: r["population"]["folds"][0].__setitem__("train_rows", 1), "fold boundaries"),
        (lambda r: r["population"].__setitem__("n_evaluation_rows", 1), "population"),
        (lambda r: r["method"].__setitem__("bootstrap_seed", 7), "method.bootstrap_seed"),
        (lambda r: r.__setitem__("schema_version", 0), "schema_version"),
    ],
)
def test_incomparable_receipts_are_refused(incumbent, mutate, expected):
    candidate = _mutated(incumbent, mutate)

    with pytest.raises(ReceiptDiffError, match=expected):
        diff_receipts(incumbent, candidate, "mismatch")


def test_dropped_evaluation_row_is_refused(incumbent):
    candidate = _mutated(incumbent, lambda r: r["rows"].pop())

    with pytest.raises(ReceiptDiffError, match="different evaluation rows"):
        diff_receipts(incumbent, candidate, "dropped row")


def test_decision_rule():
    assert verdict_for(0.0, [0.0, 0.0], 0.0, 0.0) == "NO CHANGE"
    assert verdict_for(-0.01, [-0.02, -0.005], 0.0, 0.0) == "ACCEPT"
    assert verdict_for(-0.01, [-0.02, -0.005], 0.01, 0.0) == "REJECT (log-loss guardrail)"
    assert verdict_for(-0.01, [-0.02, 0.001], 0.0, 0.0) == "INCONCLUSIVE"
    assert verdict_for(0.01, [0.001, 0.02], 0.0, 0.0) == "REJECT"


def test_override_config_applies_then_restores():
    baseline = get_config()["model"]["home_advantage"]

    with override_config({"model.home_advantage": 123.0, "model.experiment_probe": 1}):
        assert get_config()["model"]["home_advantage"] == 123.0
        assert get_config()["model"]["experiment_probe"] == 1

    assert get_config()["model"]["home_advantage"] == baseline
    assert "experiment_probe" not in get_config()["model"]


def test_override_config_rejects_a_path_through_a_scalar():
    with pytest.raises(ValueError, match="is not a section"):
        with override_config({"model.home_advantage.deeper": 1}):
            pass
