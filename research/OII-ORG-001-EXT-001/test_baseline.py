import unittest

from baseline import MODES, SEEDS, run, trials


class BaselineTests(unittest.TestCase):
    def test_repeatability_and_controls(self):
        result = run()
        self.assertEqual(result, run())
        self.assertEqual(result["evidence"], "simulated")
        self.assertEqual(len(result["runs"]), 2 * len(MODES) * len(SEEDS))
        for row in result["runs"]:
            self.assertEqual(row["total"], 120)
            self.assertEqual(len(row["shuffled_correct"]), 19)
            if row["mode"] == "no_recurrence":
                self.assertEqual(row["correct"], 60)
            if row["mode"] == "reservoir":
                self.assertGreaterEqual(row["correct"], 84)

    def test_disjoint_balanced_examples(self):
        for seed in SEEDS:
            for task in ("spatial", "temporal"):
                train = list(trials(seed * 100 + 1, task, 240))
                test = list(trials(seed * 100 + 2, task, 120))
                self.assertEqual(sum(y for _, y in train), 120)
                self.assertEqual(sum(y for _, y in test), 60)
                self.assertTrue({str(x) for x, _ in train}.isdisjoint(str(x) for x, _ in test))


if __name__ == "__main__":
    unittest.main()
