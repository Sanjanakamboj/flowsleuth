from pathlib import Path
import tempfile
import unittest

from flowsleuth.agent import diagnose
from flowsleuth.evaluation import evaluate
from flowsleuth.verifier import verify
from flowsleuth.evidence import extract_evidence


BENCHMARK = Path("evaluation/benchmark")


class AgentTests(unittest.TestCase):
    def test_agent_finds_initiating_cause_in_cascade_case(self):
        case_dir = BENCHMARK / "cases" / "case-12-cascade"
        with tempfile.TemporaryDirectory() as directory:
            trajectory = Path(directory) / "trajectory.jsonl"
            result = diagnose(case_dir, trajectory_path=trajectory)
            self.assertEqual(result["root_cause"], "numerical_scheme_overshoot")
            self.assertIn("system/fvSchemes:L3", result["evidence_ids"])
            self.assertIn("solver.log:L5", result["evidence_ids"])
            self.assertGreaterEqual(trajectory.read_text(encoding="utf-8").count("\n"), 5)

    def test_verifier_rejects_invented_evidence(self):
        case_dir = BENCHMARK / "cases" / "case-01-courant"
        evidence = extract_evidence(case_dir)
        prediction = diagnose(case_dir)
        prediction["evidence_ids"] = ["solver.log:L999"]
        result = verify(prediction, evidence)
        self.assertFalse(result.accepted)
        self.assertIn("invented", result.errors[0])

    def test_verifier_rejects_real_but_irrelevant_evidence(self):
        case_dir = BENCHMARK / "cases" / "case-12-cascade"
        evidence = extract_evidence(case_dir)
        prediction = diagnose(case_dir)
        prediction["evidence_ids"] = ["solver.log:L2"]
        result = verify(prediction, evidence)
        self.assertFalse(result.accepted)
        self.assertIn("does not support", result.errors[0])

    def test_verifier_caps_unsupported_certainty(self):
        case_dir = BENCHMARK / "cases" / "case-01-courant"
        evidence = extract_evidence(case_dir)
        prediction = diagnose(case_dir)
        prediction["confidence"] = 1.0
        result = verify(prediction, evidence)
        self.assertFalse(result.accepted)
        self.assertTrue(any("external validation" in error for error in result.errors))

    def test_agent_materially_beats_fixed_baseline(self):
        result = evaluate(BENCHMARK, diagnose)
        self.assertGreaterEqual(result["mean_score"], 90.0)

    def test_case_bundle_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            case_dir = root / "case"
            case_dir.mkdir()
            (case_dir / "case.json").write_text('{"case_id":"unsafe"}', encoding="utf-8")
            target = root / "outside.log"
            target.write_text("Courant Number mean: 1 max: 99", encoding="utf-8")
            (case_dir / "solver.log").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlinks are not allowed"):
                diagnose(case_dir)


if __name__ == "__main__":
    unittest.main()
