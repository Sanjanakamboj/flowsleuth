from pathlib import Path
import unittest

from flowsleuth.web import _case_path, _read_metrics


BENCHMARK = Path("evaluation/benchmark")


class WebTests(unittest.TestCase):
    def test_case_path_rejects_traversal(self):
        with self.assertRaisesRegex(ValueError, "invalid case id"):
            _case_path(BENCHMARK, "../ground_truth.json")

    def test_metrics_match_published_results(self):
        metrics = _read_metrics(Path("evaluation/results"))
        self.assertEqual(metrics, {"baseline": 63.42, "agent": 98.48})


if __name__ == "__main__":
    unittest.main()
