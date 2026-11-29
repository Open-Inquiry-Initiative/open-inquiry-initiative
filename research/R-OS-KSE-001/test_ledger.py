import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ledger import Ledger
from scale import AI, HUMAN, KEY, event

class Resilience(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name, "ledger.sqlite")
        self.ledger = Ledger(self.path, KEY)
        self.addCleanup(self.ledger.db.close)
        self.ledger.append(HUMAN, [event(1)])

    def test_private_and_consent(self):
        self.ledger.append(HUMAN, [event(2, scope="private", consent="private")])
        self.assertEqual(len(self.ledger.page(AI[0], 3)), 1)
        self.assertEqual(len(self.ledger.page(HUMAN[0], 3)), 2)
        for actor, record in [(AI, event(3, deps=["r2"])),
                              (HUMAN, event(3, deps=["r2"])),
                              (HUMAN, event(3, consent="private"))]:
            with self.assertRaises(PermissionError):
                self.ledger.append(actor, [record])

    def test_atomic_retry_and_reconstruction(self):
        self.assertEqual(self.ledger.append(HUMAN, [event(1)]), [1])
        with self.assertRaises(ValueError):
            self.ledger.append(HUMAN, [event(2), event(1, text="Conflict")])
        self.assertEqual(self.ledger.head()[0], 1)
        source = b"Negative fixture result"
        source_digest = hashlib.sha256(source).hexdigest()
        self.ledger.append(HUMAN, [
            event(2, kind="experiment", deps=["r1"]),
            event(3, kind="outcome", deps=["r2"], result="negative",
                  source_sha256=source_digest, **{"class": "evidence"}),
        ], sources={source_digest: source})
        self.assertEqual(len(self.ledger.page(None, 2)), 2)
        self.assertEqual(self.ledger.page(None, 3)[-1]["result"], "negative")

    def test_interrupted_write(self):
        checkpoint = self.ledger.verify()
        program = """
import os, sqlite3, sys
db = sqlite3.connect(sys.argv[1])
db.execute('BEGIN IMMEDIATE')
db.execute("INSERT INTO events VALUES (2,'lost','x','shared','{}','bad')")
os._exit(17)
"""
        child = subprocess.run([sys.executable, "-c", program, str(self.path)])
        self.assertEqual(child.returncode, 17)
        reopened = Ledger(self.path, KEY)
        try:
            self.assertEqual(reopened.verify(checkpoint), checkpoint)
        finally:
            reopened.db.close()

    def test_corrupted_record_and_truncation(self):
        checkpoint = self.ledger.verify()
        with self.assertRaises(Exception):
            self.ledger.db.execute("UPDATE events SET body='{}'")
        self.ledger.db.execute("DROP TRIGGER no_update")
        self.ledger.db.execute("UPDATE events SET body='{}'")
        with self.assertRaisesRegex(ValueError, "Integrity"):
            self.ledger.verify()
        self.ledger.db.execute("DROP TRIGGER no_delete")
        self.ledger.db.execute("DELETE FROM events")
        with self.assertRaisesRegex(ValueError, "Checkpoint"):
            self.ledger.verify(checkpoint)

    def test_fabricated_provenance_and_associations(self):
        digest = "a" * 64
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.ledger.append(HUMAN, [event(2, source_sha256=digest, **{"class": "evidence"})],
                               sources={digest: b"fabricated"})
        with self.assertRaises(PermissionError):
            self.ledger.append(AI, [event(2, source_sha256="a"*64, **{"class": "evidence"})])
        with self.assertRaises(ValueError):
            self.ledger.append(HUMAN, [event(2, kind="association", **{"class": "evidence"})])
        self.ledger.append(AI, [event(2, kind="association", deps=["r1"],
                                     text="Intentionally misleading candidate",
                                     **{"class": "inference"})])
        self.assertEqual(self.ledger.page(None, 2)[-1]["class"], "inference")

if __name__ == "__main__":
    unittest.main()
