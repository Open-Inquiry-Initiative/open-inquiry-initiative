"""Synthetic, owner-operated GHOST memory. No model, tool or execution authority."""

import hashlib
import hmac
import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


# Seconds. A caller may shorten, but never extend, a layer's retention window.
DAY = 86_400
LIMITS = {
    "working": 900, "session": DAY, "project": 90 * DAY,
    "long_term": 365 * DAY, "knowledge": 30 * DAY,
    "execution": 30 * DAY, "authorization": 30 * DAY, "audit": 90 * DAY,
}
PORTABLE = {"project", "long_term", "knowledge"}
CONTEXT = PORTABLE | {"working", "session"}
KINDS = {"remembered_fact", "inferred_preference", "generated_hypothesis"}
MAX_BYTES = 2**20


class Conflict(Exception):
    """Refresh the current version and ask the owner to resolve conflicting edits."""


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _string(s, limit=128):
    if type(s) is not str or not s.strip() or len(s.encode("utf8")) > limit:
        raise ValueError("missing or oversized text")
    return s


def _int(x, low=0, high=2**53 - 1):
    if type(x) is not int or not low <= x <= high:
        raise ValueError("integer out of range")
    return x


def _key(layer, key):
    if _string(layer) not in LIMITS:
        raise ValueError("unknown layer")
    return layer, _string(key)


def _record(layer, key, version, text, source, kind, confidence, timestamp, expires):
    _key(layer, key)
    if _string(kind) not in KINDS:
        raise ValueError("unknown epistemic status")
    if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
        raise ValueError("invalid confidence")
    _int(timestamp)
    _int(expires, timestamp + 1, timestamp + LIMITS[layer])
    return dict(layer=layer, key=key, version=_int(version, 1),
                text=_string(text, 4096), source=_string(source, 512), kind=kind,
                confidence=confidence, timestamp=timestamp, expires=expires)


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def _decode(raw, owner, approved_sha256, now):
    """Require a current digest from the owner, outside the import package."""
    data = _string(raw, MAX_BYTES).encode("utf8")
    if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), approved_sha256):
        raise PermissionError("snapshot not approved")
    obj = json.loads(data, object_pairs_hook=_unique)
    if type(obj) is not dict or set(obj) != {"schema", "owner", "identity", "records"}:
        raise ValueError("invalid envelope")
    if obj["owner"] != owner:
        raise PermissionError("different owner")
    schema = _int(obj["schema"], 1, 2)
    if type(obj["records"]) is not list:
        raise ValueError("invalid records")
    seen = set()
    result = []
    for row in obj["records"]:
        if type(row) is not dict:
            raise ValueError("invalid record")
        if schema == 1:
            # Proposed legacy fixture lacked confidence and epistemic status.
            if "kind" in row or "confidence" in row:
                raise ValueError("unexpected v1 field")
            row.update(kind="generated_hypothesis", confidence=0)
        try:
            entry = _record(**row)
        except TypeError as error:
            raise ValueError("missing or unexpected field") from error
        slot = entry["layer"], entry["key"]
        if slot[0] not in PORTABLE or slot in seen:
            raise ValueError("forbidden or repeated slot")
        if not entry["timestamp"] <= now < entry["expires"]:
            raise ValueError("snapshot contains stale or future data")
        seen.add(slot)
        result.append(entry)
    return _string(obj["identity"]), result


def _now():
    return int(time.time())


class Ghost:
    """Trusted owner console. The surrounding application authenticates the owner."""

    @classmethod
    def create(cls, path, owner, identity, *, clock=_now):
        return cls._new(path, owner, identity, clock, [])

    @classmethod
    def restore(cls, path, owner, raw, *, approved_sha256, clock=_now):
        identity, rows = _decode(raw, owner, approved_sha256, _int(clock()))
        return cls._new(path, owner, identity, clock, rows)

    @classmethod
    def _new(cls, path, owner, identity, clock, rows):
        _string(owner)
        _string(identity)
        # A destination must be absent. Never replace another device's state.
        with Path(path).open("xb"):
            pass
        db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE profile(owner TEXT, identity TEXT, state TEXT)")
                db.execute("INSERT INTO profile VALUES(?,?,'active')", (owner, identity))
                db.execute("""CREATE TABLE memory(
                    layer TEXT, name TEXT, version INTEGER, allowed INTEGER,
                    body TEXT, PRIMARY KEY(layer,name))""")
                db.executemany("INSERT INTO memory VALUES(?,?,?,0,?)", [
                    (r["layer"], r["key"], r["version"], _encode(r)) for r in rows
                ])
        finally:
            db.close()
        return cls(path, owner, clock=clock)

    def __init__(self, path, owner, *, clock=_now):
        self.owner = _string(owner)
        self.clock = clock
        self.db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)
        try:
            self.db.execute("PRAGMA secure_delete=ON")
            self.db.execute("PRAGMA synchronous=FULL")
            with self._tx(manage=True):
                self.identity, = self.db.execute("SELECT identity FROM profile").fetchone()
        except BaseException:
            self.close()
            raise

    def close(self):
        self.db.close()

    @contextmanager
    def _tx(self, *, manage=False, write=False):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            row = self.db.execute("SELECT state FROM profile WHERE owner=?", (self.owner,)).fetchone()
            if not row or not (row[0] == "active" or (manage and row[0] == "suspended")):
                raise PermissionError("access denied")
            yield self.db

    def grant(self, layer, key):
        with self._tx(write=True) as db:
            db.execute("""INSERT INTO memory VALUES(?,?,0,1,NULL)
                          ON CONFLICT(layer,name) DO UPDATE SET allowed=1""", _key(layer, key))

    def revoke(self, layer, key):
        with self._tx(manage=True, write=True) as db:
            db.execute("UPDATE memory SET allowed=0 WHERE layer=? AND name=?", _key(layer, key))

    def _slot(self, layer, key):
        row = self.db.execute("""SELECT version,body FROM memory
                                 WHERE layer=? AND name=? AND allowed=1""", _key(layer, key)).fetchone()
        if row is None:
            raise PermissionError("no consent")
        return row

    def version(self, layer, key):
        with self._tx():
            return self._slot(layer, key)[0]

    def put(self, layer, key, text, *, source, expected, kind="remembered_fact",
            confidence=1.0, ttl=None):
        """Compare and swap. Corrections replace the active value."""
        with self._tx(write=True) as db:
            version, _ = self._slot(layer, key)
            if _int(expected) != version:
                raise Conflict("stale memory revision")
            now = _int(self.clock())
            ttl = LIMITS[layer] if ttl is None else _int(ttl, 1, LIMITS[layer])
            row = _record(layer, key, version + 1, text, source, kind,
                          confidence, now, now + ttl)
            db.execute("UPDATE memory SET version=?,body=? WHERE layer=? AND name=?",
                       (version + 1, _encode(row), layer, key))
            return version + 1

    def _read_at(self, layer, key, now):
        _, body = self._slot(layer, key)
        if body:
            row = json.loads(body)
            if row["timestamp"] <= now < row["expires"]:
                return dict(row, trusted_instruction=False)
        raise LookupError("missing or stale record")

    def read(self, layer, key):
        with self._tx():
            return self._read_at(layer, key, _int(self.clock()))

    def check_snapshot(self, *records):
        """Revalidate every disclosed input under one owner, SQLite snapshot and clock."""
        with self._tx():
            now = _int(self.clock())
            for row in records:
                if self._read_at(row["layer"], row["key"], now) != row:
                    raise LookupError("changed record")

    def _collect(self, layers):
        now = _int(self.clock())
        rows = self.db.execute("""SELECT layer,body FROM memory
                                  WHERE allowed=1 AND body IS NOT NULL ORDER BY layer,name""")
        for layer, body in rows:
            if layer in layers:
                row = json.loads(body)
                if row["timestamp"] <= now < row["expires"]:
                    yield row

    def context(self):
        with self._tx():
            return [dict(row, trusted_instruction=False) for row in self._collect(CONTEXT)]

    def export(self):
        with self._tx(manage=True):
            raw = _encode(dict(schema=2, owner=self.owner, identity=self.identity,
                               records=list(self._collect(PORTABLE))))
            return _string(raw, MAX_BYTES)

    def delete(self, layer, key):
        with self._tx(manage=True, write=True) as db:
            db.execute("""UPDATE memory SET body=NULL,allowed=0,version=version+1
                          WHERE layer=? AND name=?""", _key(layer, key))

    def purge(self, *, end_session=False):
        """Drop expired bodies and optionally end the working and session scopes."""
        with self._tx(manage=True, write=True) as db:
            now = _int(self.clock())
            rows = db.execute("SELECT layer,name,body FROM memory").fetchall()
            for layer, name, body in rows:
                if ((body and json.loads(body)["expires"] <= now)
                        or (end_session and layer in {"working", "session"})):
                    db.execute("""UPDATE memory SET body=NULL,allowed=0,version=version+1
                                  WHERE layer=? AND name=?""", (layer, name))

    def suspend(self):
        with self._tx(manage=True, write=True) as db:
            db.execute("UPDATE profile SET state='suspended'")

    def resume(self):
        with self._tx(manage=True, write=True) as db:
            db.execute("UPDATE profile SET state='active'")

    def terminate(self, *, confirm):
        with self._tx(manage=True, write=True) as db:
            if confirm != self.identity:
                raise PermissionError("confirm companion identity")
            db.execute("DELETE FROM memory")
            db.execute("UPDATE profile SET state='terminated', owner=NULL, identity=NULL")


def reload_trials():
    """Twenty fresh store pairs. Device labels represent simulated endpoints only."""
    results = []
    with TemporaryDirectory() as root:
        for i in range(20):
            clock = lambda: 1_700_000_000 + i
            owner = "synthetic-owner"
            source = Ghost.create(Path(root) / f"src{i}", owner, f"ghost-{i}", clock=clock)
            try:
                source.grant("project", "step")
                source.put("project", "step", str(i), source="synthetic", expected=0)
                raw = source.export()
                digest = hashlib.sha256(raw.encode()).hexdigest()
            finally:
                source.close()
            start = time.perf_counter_ns()
            dest = Path(root) / f"dst{i}"
            target = Ghost.restore(dest, owner, raw, approved_sha256=digest, clock=clock)
            try:
                closed = target.context() == []
                target.grant("project", "step")
            finally:
                target.close()
            reopened = Ghost(dest, owner, clock=clock)
            try:
                exact = reopened.export() == raw and reopened.read("project", "step")["text"] == str(i)
                results.append(dict(trial=i, sha256=digest, exact=exact, no_grants=closed,
                                    elapsed_ns=time.perf_counter_ns() - start))
            finally:
                reopened.close()
    return results
