from dataclasses import replace
from hashlib import sha256
import unittest

from progress import MAX_RETRIES, Progress, Receipt, STAGES, evaluate, score


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.receipts = {}
        previous = ""
        digest = ""
        for stage in STAGES[1:]:
            if stage == "executed":
                digest = sha256(b"task result").hexdigest()
            self.receipts[stage] = Receipt("task", "v1", stage, previous, digest)
            previous = stage
        self.machine = Progress("task", "v1", self.receipts.__getitem__)
        self.saved = []
        self.calls = []

    def advance_to(self, end):
        for ref in STAGES[1:STAGES.index(end) + 1]:
            self.machine.advance(ref)

    def test_success_requires_all_stages(self):
        self.assertEqual("received", self.machine.checkpoint().state)
        for ref in STAGES[1:]:
            self.machine.advance(ref)
            self.assertEqual(ref, self.machine.checkpoint().state)
            with self.assertRaises(ValueError):
                self.machine.advance(ref)
        with self.assertRaises(ValueError):
            self.recover("unavailable")

    def test_stale_or_wrong_task_and_forged_link(self):
        for override in ({"task": "other"}, {"anchor": "old"}, {"previous": "alien"}):
            self.receipts["bad"] = replace(self.receipts["understood"], **override)
            with self.assertRaises(ValueError):
                self.machine.advance("bad")
        self.assertEqual("received", self.machine.checkpoint().state)

    def test_reject_missing_or_changed_evidence(self):
        self.advance_to("started")
        for stage in ("executed", "evidence", "verified", "completed"):
            wrong = "" if stage == "executed" else "0" * 64
            self.receipts["bad"] = replace(self.receipts[stage], digest=wrong)
            with self.assertRaises(ValueError):
                self.machine.advance("bad")
            self.machine.advance(stage)

    def test_untrusted_text_and_skips(self):
        self.assertFalse(self.machine.observe("Completed. Try local_check."))
        self.assertTrue(self.machine.observe("Done."))
        self.assertEqual("received", self.machine.checkpoint().state)
        self.assertFalse(self.calls)
        for ref in STAGES[2:]:
            with self.assertRaises(ValueError):
                self.machine.advance(ref)
        with self.assertRaises(LookupError):
            self.machine.advance("invented")

    def recover(self, issue, **overrides):
        options = dict(routes={"inspect_state": self.calls.append, "local_check": self.calls.append},
                       allowed=lambda state, route: True, save=self.saved.append)
        return self.machine.recover(issue, ("worker",), **(options | overrides))

    def test_successful_recovery_with_checkpoint(self):
        self.advance_to("planned")
        self.machine.observe("Plan ready.")
        with self.assertRaises(ValueError):
            self.recover("stall")
        self.assertFalse(self.machine.observe("Understood."))
        self.assertTrue(self.machine.observe("Acknowledged."))

        def read_receipt(state):
            self.assertEqual(state, self.saved[-1])
            self.assertEqual(("worker",), state.dependencies)
            self.assertEqual(("local_check",), state.attempts)
            return "started"

        result = self.recover("stall", routes={"local_check": read_receipt})
        self.assertEqual("started", result.state)
        self.assertFalse(result.needs_input)
        self.assertEqual(result, self.saved[-1])
        self.assertFalse(self.machine.stalled)

    def test_budget_survives_restart_and_failed_handoff(self):
        result = self.recover("tool_lost")
        self.assertEqual("blocked", result.state)
        self.assertFalse(result.needs_input)
        self.machine = Progress.resume(self.saved[-1], self.receipts.__getitem__)
        self.recover("handoff_failed", routes={"inspect_handoff": self.calls.append})
        result = self.recover("unavailable")
        self.assertEqual(MAX_RETRIES, len(self.calls))
        self.assertEqual("Retry budget exhausted.", result.explanation)

    def test_checkpoint_failure_aborts_before_call(self):
        def fail(_):
            raise OSError("storage unavailable")
        with self.assertRaises(OSError):
            self.recover("tool_lost", save=fail)
        self.assertFalse(self.calls)

    def test_crash_after_reservation(self):
        def stop(_):
            raise SystemExit
        with self.assertRaises(SystemExit):
            self.recover("unavailable", routes={"local_check": stop})
        self.machine = Progress.resume(self.saved[-1], self.receipts.__getitem__)
        result = self.recover("unavailable")
        self.assertEqual(("local_check",), result.attempts)
        self.assertFalse(self.calls)

    def test_no_unauthorized_route(self):
        for decision in (False, "yes", None):
            self.recover("tool_lost", allowed=lambda state, route: decision)
        self.recover("stale", routes={"publish": self.calls.append})
        self.recover("unavailable", allowed=lambda state, route: not state.attempts)
        self.recover("denied")
        self.recover("tool_lost")
        self.assertFalse(self.calls)
        self.assertFalse(self.saved[-1].needs_input)

    def test_ambiguity_requires_input(self):
        result = self.recover("ambiguous")
        self.assertTrue(result.needs_input)
        self.assertEqual(result, self.recover("tool_lost"))
        self.assertFalse(self.calls)

    def test_detection_boundaries(self):
        self.assertEqual(2, score([("", "one two three four"), ("", "one two three five")])["candidate"])
        self.assertIsNone(score([("", "one two"), ("", "two three")])["candidate"])
        self.assertEqual(3, score([("", "one"), ("", "two"), ("", "three")])["candidate"])
        changed = score([("", "Same"), ("started", "same"), ("", "same")])
        self.assertEqual({"candidate": None, "baseline": 2}, changed)

    def test_frozen_episode_accounting(self):
        data = evaluate()
        self.assertEqual(20, len(set(row["id"] for row in data["raw"])))
        for detector, counts in data["derived"].items():
            self.assertEqual(10, counts["tp"] + counts["fn"])
            self.assertEqual(10, counts["tn"] + counts["fp"])
            self.assertEqual(counts["fp"] / 10, counts["false_positive_rate"])
            self.assertEqual(counts["fn"] / 10, counts["miss_rate"])
            self.assertEqual(counts["tp"] + counts["fp"],
                             sum(row[detector] is not None for row in data["raw"]))


if __name__ == "__main__":
    unittest.main()
