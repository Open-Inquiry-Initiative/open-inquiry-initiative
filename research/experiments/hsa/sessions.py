"""Trusted checkpoint adapter and extended synthetic conversation trace."""
from contextlib import closing
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from progress import Checkpoint, Progress, Receipt, STAGES
from workload import distribution


class Journal:
    """Expected revision and receipt resolver are supplied by the trusted controller."""

    def __init__(self, path, *, create=False):
        path = Path(path)
        if create:
            path.touch(exist_ok=False)
        self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)
        self.db.execute("PRAGMA synchronous=FULL")
        if create:
            self.db.execute("CREATE TABLE tasks(task TEXT PRIMARY KEY, revision INTEGER, body TEXT)")

    def close(self):
        self.db.close()

    def save(self, checkpoint, expected, *, interrupt=False):
        raw = json.dumps(asdict(checkpoint), sort_keys=True)
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT revision FROM tasks WHERE task=?", (checkpoint.task,)).fetchone()
            if (row[0] if row else 0) != expected:
                raise ValueError("stale write")
            db.execute("INSERT OR REPLACE INTO tasks VALUES(?,?,?)",
                       (checkpoint.task, expected+1, raw))
            if interrupt:
                raise InterruptedError("synthetic interruption")
        return expected+1

    def load(self, task, anchor, expected, resolve):
        row = self.db.execute("SELECT revision, body FROM tasks WHERE task=?", (task,)).fetchone()
        if not row or row[0] != expected:
            raise ValueError("checkpoint unavailable")
        data = json.loads(row[1])
        if data["task"] != task or data["anchor"] != anchor:
            raise ValueError("wrong revision")
        for k in ("refs", "attempts", "dependencies"):
            if type(data[k]) is not list or any(type(s) is not str for s in data[k]):
                raise ValueError("invalid checkpoint")
            data[k] = tuple(data[k])
        return Progress.resume(Checkpoint(**data), resolve)


def exercise():
    rows = []
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "journal.db"
        with closing(Journal(path, create=True)):
            pass
        for i in range(128):
            task = f"read-{i}"
            resolve = {}
            monitor = Progress(task, "v1", resolve.__getitem__)
            digest = ""
            alarm = 0
            interrupted = False
            elapsed = 0
            revision = 0
            with closing(Journal(path)) as store:
                for stage in STAGES[1:]:
                    if stage == "executed":
                        digest = sha256(task.encode()).hexdigest()
                    prev = monitor.refs[-1] if monitor.refs else ""
                    resolve[stage] = Receipt(task, "v1", stage, prev, digest)
                    monitor.advance(stage)
                    alarm += int(monitor.observe("Understood."))
                    if stage == "started":
                        try:
                            revision = store.save(monitor.checkpoint(), revision, interrupt=i % 8 == 0)
                        except InterruptedError:
                            interrupted = True
                        start = perf_counter_ns()
                        with closing(Journal(path)) as reader:
                            monitor = reader.load(task, "v1", revision, resolve.__getitem__)
                        if interrupted:
                            monitor.advance(stage)
                            revision = store.save(monitor.checkpoint(), revision)
                        elapsed = perf_counter_ns()-start
                    else:
                        revision = store.save(monitor.checkpoint(), revision)
                end = store.load(task, "v1", revision, resolve.__getitem__).checkpoint()
                rows.append({"task": task, "turns": len(end.refs), "alarms": alarm,
                             "interrupted": interrupted, "recovery_ns": elapsed,
                             "exact": end.refs == STAGES[1:] and end.state == "completed"})
    return {"raw": rows, "turns": sum(r["turns"] for r in rows),
            "interruptions": sum(r["interrupted"] for r in rows),
            "exact": sum(r["exact"] for r in rows), "alarms": sum(r["alarms"] for r in rows),
            "interrupted_recovery": distribution([r["recovery_ns"] for r in rows if r["interrupted"]])}
