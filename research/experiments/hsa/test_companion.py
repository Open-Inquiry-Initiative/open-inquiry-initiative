from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from companion import continue_project, demo, Request
from ghost import Ghost
from progress import STAGES
import providers


class Continuation(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.g = Ghost.create(Path(root.name) / "store", "alice", "unit")
        self.addCleanup(self.g.close)
        self.req = Request("alice", "unit", "step", 1)
        for key, text in [("step", "publish this"), ("other", "unrelated")]:
            self.g.grant("project", key)
            self.g.put("project", key, text, expected=0, source="fixture")

    def blocked(self, result):
        self.assertEqual(result["state"], "blocked")
        self.assertNotIn("publish this", str(result))
        self.assertNotIn("completed", result["checkpoint"]["refs"])
        self.assertEqual(result["evidence"], {})
        self.assertEqual(result["receipts"], [])

    def test_saved_preferences_and_network_switch(self):
        normal, fallback = demo()
        self.assertEqual(normal["evidence"]["provider"], "mock-network")
        self.assertEqual(fallback["evidence"]["provider"], "offline")
        for report in (normal, fallback):
            self.assertIn('"Iris"', report["display"])
            self.assertIn('Source "fixture"', report["display"])
            self.assertIn("generated hypothesis", report["display"])
            self.assertIn("0.6", report["display"])
            self.assertEqual(report["checkpoint"]["refs"], STAGES[1:])
            self.assertEqual(report["evidence"]["observed"], report["evidence"]["expected"])

    def test_project_scoping_and_no_writes(self):
        raw = self.g.export()
        with patch.object(providers, "route", wraps=providers.route) as route:
            report = continue_project(self.g, self.req)
            self.assertEqual(route.call_args.args[1], [self.g.read("project", "step")])
        self.assertIn('Saved text "publish this"', report["display"])
        self.assertIn("No project action taken", report["display"])
        self.assertNotIn("unrelated", str(report))
        self.assertEqual(self.g.export(), raw)

    def test_ambiguous_stale_foreign_and_revoked(self):
        with patch.object(providers, "route") as route:
            for change in (dict(key=""), dict(revision=2), dict(owner="bob"), dict(identity="other")):
                self.blocked(continue_project(self.g, replace(self.req, **change)))
            self.g.revoke("project", "step")
            self.blocked(continue_project(self.g, self.req))
            route.assert_not_called()

    def test_suspension_during_read(self):
        original = providers.route

        def interrupt(*args, **kwargs):
            result = original(*args, **kwargs)
            self.g.suspend()
            return result

        with patch.object(providers, "route", side_effect=interrupt):
            self.blocked(continue_project(self.g, self.req))

    def test_name_revoked_during_style_read(self):
        for key, text in [("companion/name", "RevokedSyntheticName"), ("companion/style", "detail")]:
            self.g.grant("long_term", key)
            self.g.put("long_term", key, text, expected=0, source="fixture")
        original = self.g.read
        revoked = []

        def interrupt(layer, key):
            if (layer, key) == ("long_term", "companion/style"):
                self.g.revoke("long_term", "companion/name")
                revoked.append(True)
            return original(layer, key)

        with patch.object(self.g, "read", side_effect=interrupt):
            result = continue_project(self.g, self.req)
        self.assertEqual(revoked, [True])
        self.assertNotIn("RevokedSyntheticName", str(result))
        self.blocked(result)

    def test_mismatched_result_never_verified(self):
        forged = dict(answer="substitution", state="executed", trusted_instruction=False,
                      provider="mock-network")
        with patch.object(providers, "route", return_value=forged):
            result = continue_project(self.g, self.req)
        self.blocked(result)
        self.assertNotIn("verified", result["checkpoint"]["refs"])
        self.assertNotIn("substitution", str(result))

    def test_recovery_and_bounded_failure(self):
        with patch.object(providers, "route", side_effect=ConnectionError):
            result = continue_project(self.g, self.req)
            self.assertEqual(result["state"], "completed")
            self.assertEqual(result["evidence"]["provider"], "offline")
            self.assertEqual(result["retries"][0]["attempts"], ("local_check",))
            with patch.object(providers, "execute", side_effect=ConnectionError) as local:
                self.blocked(continue_project(self.g, self.req))
                local.assert_called_once()

    def test_no_retry_after_revocation(self):
        def revoke(*args, **kwargs):
            self.g.revoke("project", "step")
            raise ConnectionError

        with patch.object(providers, "route", side_effect=revoke), patch.object(providers, "execute") as local:
            self.blocked(continue_project(self.g, self.req))
            local.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
