from pathlib import Path

from flowsleuth.agent import diagnose
from flowsleuth.evaluation import evaluate
from flowsleuth.verifier import verify
from flowsleuth.evidence import extract_evidence


BENCHMARK = Path("evaluation/benchmark")


def test_agent_finds_initiating_cause_in_cascade_case(tmp_path):
    case_dir = BENCHMARK / "cases" / "case-12-cascade"
    trajectory = tmp_path / "trajectory.jsonl"
    result = diagnose(case_dir, trajectory_path=trajectory)
    assert result["root_cause"] == "numerical_scheme_overshoot"
    assert "system/fvSchemes:L3" in result["evidence_ids"]
    assert "solver.log:L5" in result["evidence_ids"]
    assert trajectory.read_text(encoding="utf-8").count("\n") >= 5


def test_verifier_rejects_invented_evidence():
    case_dir = BENCHMARK / "cases" / "case-01-courant"
    evidence = extract_evidence(case_dir)
    prediction = diagnose(case_dir)
    prediction["evidence_ids"] = ["solver.log:L999"]
    result = verify(prediction, evidence)
    assert not result.accepted
    assert "invented" in result.errors[0]


def test_agent_materially_beats_fixed_baseline():
    result = evaluate(BENCHMARK, diagnose)
    assert result["mean_score"] >= 90.0

