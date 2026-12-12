"""Disposable comparison fixtures. A passing negative control confirms a failure."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest

import historical
from witness import Denied, Model, issue, provision, sealed, transaction

RAW = []


def worker():
    data = json.load(sys.stdin)
    keys = [bytes.fromhex(k) for k in data["keys"]]
    service = Model(data["path"], *keys, clock=lambda: 100)
    rid = data["request"]
    packet = issue(*keys[:2], data.get("old_session") or service.session, 1, rid, "allow-" + rid, 200, data["version"])

    def interrupt(point):
        if data["fault"] == point:
            os._exit({"before_commit": 77, "after_commit": 78, "after_delivery": 79}[point])

    try:
        if data["fault"] == "after_delivery":
            service.reconcile(fault=interrupt)
        else:
            service.execute(packet, fault=interrupt)
    except Denied as exc:
        print(str(exc))
        return 10
    print("committed")
    return 0


class Diagnostics(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "model"
        self.keys = tuple(secrets.token_bytes(32) for _ in range(3))
        self.admin = self.keys[0]
        provision(self.path, self.keys[2])
        self.model = self.restart()
        self.p = self.approve()
        self.log = {"id": self._testMethodName, "observations": []}
        RAW.append(self.log)
        self.start = time.perf_counter_ns()

    def tearDown(self):
        self.log["elapsed_ns"] = time.perf_counter_ns() - self.start

    def record(self, **row):
        self.log["observations"].append(row)

    def restart(self):
        return Model(self.path, *self.keys, clock=lambda: 100)

    def approve(self, rid="r", aid="allow-r", version=0, epoch=1, expires=200, scope="increment"):
        return issue(*self.keys[:2], self.model.session, epoch, rid, aid, expires, version, scope)

    def state(self, total, consumed, version=None):
        status = self.model.status()
        self.record(status=status)
        self.assertEqual((status["total"], status["consumed"]), (total, consumed))
        if version is not None:
            self.assertEqual(status["version"], version)

    def denied(self, p, reason):
        with self.assertRaisesRegex(Denied, reason) as err:
            self.model.execute(p)
        self.record(denied=str(err.exception))

    def run_child(self, fault, expected, rid="r", version=0):
        start = time.perf_counter_ns()
        data = dict(path=str(self.path), keys=[k.hex() for k in self.keys],
                    request=rid, version=version, fault=fault)
        if fault == "stale_session":
            data["old_session"] = self.model.session
        result = subprocess.run([sys.executable, "-E", "-s", "-B", __file__, "--child"],
                                input=json.dumps(data), text=True, capture_output=True, timeout=12)
        self.record(child_exit=result.returncode, point=fault, reply=result.stdout.strip(),
                    subprocess_ns=time.perf_counter_ns() - start)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stdout.strip()

    def head(self):
        with transaction(self.path / "witness") as db:
            return hashlib.sha256(sealed(db, self.keys[2])).hexdigest()

    def snapshot(self, names=("app",)):
        return {name: (self.path / name).read_bytes() for name in names}

    def restore(self, snap):
        # All connections closed. Never touch a live or non-fixture database.
        for name, raw in snap.items():
            (self.path / name).write_bytes(raw)

    def test_00_reconstruction_only(self):
        trace = historical.reconstruction()
        self.record(**trace)
        self.assertEqual(trace["accepted"], dict(first=True, immediate=False, reopened=False,
                                                same_epoch_restore=True, sequence_reset=True))
        self.assertEqual(trace["rollback_resistance"], "FAIL")
        self.assertEqual(historical.reproduce(self.path)["original"], "BLOCKED")

    def test_01_immediate_request_and_approval(self):
        self.assertEqual(self.model.execute(self.p), 1)
        self.denied(self.p, "consumed")
        self.denied(self.approve("r", "new", 1), "consumed")
        self.denied(self.approve("new", "allow-r", 1), "consumed")
        self.state(1, 1, 1)

    def test_02_real_process_restart(self):
        self.assertIn("session", self.run_child("stale_session", 10))
        self.run_child("normal", 0)
        self.assertEqual(self.run_child("normal", 10, version=1), "consumed")
        self.state(1, 1)

    def test_03_concurrent_duplicates(self):
        start = threading.Barrier(8, timeout=10)

        def submit(_):
            start.wait()
            try:
                self.model.execute(self.p)
                return "accepted"
            except Denied as exc:
                return str(exc)

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(submit, range(8)))
        self.record(outcomes=outcomes)
        self.assertEqual(outcomes.count("accepted"), 1)
        self.assertEqual(outcomes.count("consumed"), 7)
        self.state(1, 1)

    def test_04_same_epoch_restore(self):
        for scope in ("read", "increment"):
            snap = self.snapshot()
            s = self.model.status()
            p = self.approve(scope, scope, s["version"], s["epoch"], scope=scope)
            self.model.execute(p)
            self.denied(p, "consumed")
            self.restore(snap)
            self.denied(p, "divergence")
            self.model = self.restart()
            self.denied(p, "session")
            self.denied(self.approve(scope, "resign", s["version"], s["epoch"], scope=scope),
                        "divergence")
            self.model.recover_projection(self.admin, self.head())
            self.denied(self.approve(scope, "resign", s["version"]+2, s["epoch"]+1), "consumed")
        self.state(1, 2, 4)

    def test_05_cross_epoch_restore(self):
        snap = self.snapshot()
        self.model.revoke(self.admin)
        self.denied(self.p, "epoch")
        self.restore(snap)
        self.denied(self.p, "divergence")
        self.model.recover_projection(self.admin, self.head())
        self.denied(self.p, "epoch")
        self.state(0, 0, 2)

    def test_06_partial_transaction(self):
        def abort(point):
            if point == "after_consumption":
                raise sqlite3.OperationalError("simulated storage failure")
        with self.assertRaisesRegex(Denied, "storage"):
            self.model.execute(self.p, fault=abort)
        self.state(0, 0, 0)
        self.model.execute(self.p)
        self.state(1, 1, 1)

    def test_07_process_interruption(self):
        self.run_child("before_commit", 77)
        self.state(0, 0, 0)
        self.run_child("after_commit", 78)
        start = time.perf_counter_ns()
        self.denied(self.p, "divergence")
        self.model.recover_projection(self.admin, self.head())
        self.record(recovery_ns=time.perf_counter_ns()-start)
        self.denied(self.approve(version=2, epoch=2), "consumed")
        self.state(1, 1, 2)
        self.assertEqual(self.model.reconcile(), 1)

    def test_08_expiry_boundary(self):
        self.denied(self.approve(expires=100), "expired")
        self.denied(self.approve(expires=99), "expired")
        self.state(0, 0)

    def test_09_session_mismatch(self):
        self.model = self.restart()
        self.denied(self.p, "session")
        self.denied(replace(self.p, session=self.model.session), "credential")
        self.state(0, 0)

    def test_10_unavailable_ledger(self):
        path = self.path / "witness"
        path.rename(self.path / "offline")
        self.denied(self.p, "storage")
        self.assertFalse(path.exists())
        (self.path / "offline").rename(path)
        self.state(0, 0)

    def test_11_state_divergence_and_tamper(self):
        with transaction(self.path / "app") as db:
            db.execute("UPDATE projection SET snapshot=x'00'")
        self.denied(self.p, "divergence")
        with self.assertRaises(Denied):
            self.model.recover_projection(self.keys[1], self.head())
        with self.assertRaises(Denied):
            self.model.recover_projection(self.admin, "0"*64)
        self.model.recover_projection(self.admin, self.head())
        self.state(0, 0, 1)
        p = self.approve(epoch=2, version=1)
        self.model.execute(p)
        with transaction(self.path / "witness") as db:
            db.execute("DELETE FROM ledger")
        self.denied(p, "seal")

    def test_12_all_state_rollback_negative(self):
        snap = self.snapshot(("app", "witness", "sink"))
        self.model.execute(self.p)
        self.assertEqual(self.model.reconcile(), 1)
        self.restore(snap)
        self.assertEqual(self.model.execute(self.p), 1)
        self.assertEqual(self.model.reconcile(), 1)
        self.restore(snap)
        self.model = self.restart()
        self.denied(self.p, "session")
        self.assertEqual(self.model.execute(self.approve()), 1)
        self.record(rollback_resistance="FAIL", live_reaccepted=True,
                    fresh_session_resigned_id_reaccepted=True, accepted_across_restores=3)
        self.state(1, 1)

    def test_13_outbox_crash_ack_gap(self):
        self.model.execute(self.p)
        self.run_child("after_delivery", 79)
        for _ in range(3):
            self.assertEqual(self.model.reconcile(), 1)
        self.record(delivered=1, redrives=3)
        with transaction(self.path / "sink") as db:
            db.execute("UPDATE applied SET amount=2")
        with self.assertRaisesRegex(Denied, "sink conflict"):
            self.model.reconcile()

    def test_14_malformed_privilege_and_stale(self):
        for bad in (None, {}, replace(self.p, scope="read"), self.approve(scope="publish"),
                    replace(self.p, epoch=True), replace(self.p, client_mac=b"x"),
                    self.approve(rid="X"*65), replace(self.p, grant_mac=self.p.client_mac)):
            self.denied(bad, "credential")
        with self.assertRaises(Denied):
            self.model.revoke(self.keys[1])
        self.denied(self.approve(version=1), "stale version")
        self.state(0, 0)

    def test_15_repeat_and_restart(self):
        for version in range(100):
            rid = f"item{version}"
            p = self.approve(rid, rid, version)
            self.assertEqual(self.model.execute(p), version+1)
            with self.assertRaisesRegex(Denied, "consumed"):
                self.model.execute(p)
            self.record(version=version+1, accepted=1, denied=1)
        for version in range(100, 108):
            self.run_child("normal", 0, f"item{version}", version)
            self.assertEqual(self.run_child("normal", 10, f"item{version}", version+1), "consumed")
        self.state(108, 108, 108)

    def test_16_sink_rollback_negative(self):
        snap = self.snapshot(("sink",))
        self.model.execute(self.p)
        first = self.model.reconcile()
        self.restore(snap)
        second = self.model.reconcile()
        self.record(commits_across_sink_restore=first+second, sink_rollback_resistance="FAIL")
        self.assertEqual((first, second), (1, 1))

    def test_17_rollback_witness_only(self):
        snap = self.snapshot(("witness",))
        self.model.execute(self.p)
        current = self.head()
        self.restore(snap)
        self.denied(self.p, "divergence")
        with self.assertRaisesRegex(Denied, "head"):
            self.model.recover_projection(self.admin, current)

    def test_18_invalid_sink_no_partial_delivery(self):
        self.model.execute(self.p)
        with transaction(self.path / "sink") as db:
            db.execute("INSERT INTO applied VALUES ('unexpected',1)")
        with self.assertRaisesRegex(Denied, "sink conflict"):
            self.model.reconcile()
        with transaction(self.path / "sink") as db:
            rows = db.execute("SELECT * FROM applied").fetchall()
        self.record(after_refusal=rows)
        self.assertEqual(rows, [("unexpected", 1)])

    def test_19_unencodable_witness_state(self):
        with transaction(self.path / "witness") as db:
            db.execute("UPDATE state SET total=x'01'")
        self.denied(self.p, "invalid witness data")


if __name__ == "__main__":
    if sys.argv[1:] == ["--child"]:
        sys.exit(worker())
    unittest.main(verbosity=2)
