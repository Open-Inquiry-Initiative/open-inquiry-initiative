from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from sessions import Journal
from progress import Receipt, Progress


class Checkpoints(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Journal(Path(tmp.name) / "demo", create=True)
        self.addCleanup(self.store.close)
        self.source = {"u": Receipt("read", "v1", "understood", "")}
        self.monitor = Progress("read", "v1", self.source.__getitem__)
        self.monitor.advance("u")
        self.store.save(self.monitor.checkpoint(), 0)

    def load(self):
        return self.store.load("read", "v1", 1, self.source.__getitem__)

    def test_stale_overwrite_and_missing_receipt(self):
        with self.assertRaises(ValueError):
            self.store.save(self.monitor.checkpoint(), 0)
        with self.assertRaises(ValueError):
            self.store.load("read", "v2", 1, self.source.__getitem__)
        self.source.clear()
        with self.assertRaises(LookupError):
            self.load()

    def test_truncated_record(self):
        with self.store.db as db:
            db.execute("UPDATE tasks SET body='{'")
        with self.assertRaises(ValueError):
            self.load()

    def test_interrupted_retry_remains_reserved(self):
        def stop(*args):
            raise InterruptedError
        saved = []
        def save(cp):
            self.store.save(cp, len(saved)+1)
            saved.append(cp)
        self.monitor.recover("unavailable", ("source",), routes={"local_check": stop},
                             allowed=lambda *_: True, save=save)
        restored = self.store.load("read", "v1", 3, self.source.__getitem__)
        self.assertEqual(("local_check",), restored.attempts)
        self.assertEqual("blocked", restored.checkpoint().state)
        with self.assertRaises(InterruptedError):
            self.store.save(restored.checkpoint(), 3, interrupt=True)
        self.assertEqual(restored.checkpoint(),
                         self.store.load("read", "v1", 3, self.source.__getitem__).checkpoint())
