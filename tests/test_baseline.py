from pathlib import Path

from flowsleuth.baseline import diagnose
from flowsleuth.evaluation import evaluate


BENCHMARK = Path("evaluation/benchmark")


def test_baseline_returns_bounded_structured_diagnosis():
    prediction = diagnose(BENCHMARK / "cases" / "case-01-courant")
    assert prediction["root_cause"] == "courant_instability"
    assert 0.0 <= prediction["confidence"] <= 1.0
    assert prediction["evidence_ids"]
    assert prediction["human_approval_required"] is True


def test_evaluation_has_fixed_case_count_and_bounded_score():
    result = evaluate(BENCHMARK, diagnose)
    assert result["case_count"] == 12
    assert 0.0 <= result["mean_score"] <= 100.0

