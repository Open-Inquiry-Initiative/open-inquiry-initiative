"""Proposed CORE-006-R08 diagnostic model, synthetic counters only.

The witness is ASSUMED to survive application rollback. This local double
cannot enforce the assumption. Never use this fixture as a service.
"""
from contextlib import closing, contextmanager
from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import sqlite3
import time


class Denied(Exception):
    """No permission to execute. On an uncertain commit reconcile before retry."""


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def tag(key, label, value):
    return hmac.digest(key, label + b"\0" + encode(value), "sha256")


@dataclass(frozen=True)
class Packet:
    session: str
    epoch: int
    request: str
    approval: str
    scope: str
    expires: int
    version: int
    grant_mac: bytes
    client_mac: bytes

    def fields(self):
        return [self.session, self.epoch, self.request, self.approval, self.scope,
                self.expires, self.version]


def issue(owner_key, client_key, session, epoch, request, approval, expires,
          version, scope="increment"):
    """Trusted test issuer only. One signed approval binds one exact operation."""
    fields = [session, epoch, request, approval, scope, expires, version]
    return Packet(*fields, tag(owner_key, b"approve", fields), tag(client_key, b"client", fields))


@contextmanager
def transaction(path):
    """Never create lost databases while handling requests."""
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                                     timeout=5, isolation_level=None)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
    except (sqlite3.Error, OSError, UnicodeError) as exc:
        raise Denied("storage unavailable or uncertain") from exc


def image(db):
    state = db.execute("SELECT epoch,version,total FROM state").fetchall()
    ledger = db.execute("SELECT request,approval,scope,epoch,version FROM ledger ORDER BY version").fetchall()
    if len(state) != 1:
        raise Denied("missing state")
    try:
        return encode([state[0], ledger])
    except (TypeError, ValueError) as exc:
        raise Denied("invalid witness data") from exc


def sealed(db, key):
    snap = image(db)
    expected = hmac.digest(key, b"state\0" + snap, "sha256")
    if db.execute("SELECT mac FROM seal").fetchall() != [(expected,)]:
        raise Denied("invalid witness seal")
    return snap


def reseal(db, key):
    snap = image(db)
    db.execute("DELETE FROM seal")
    db.execute("INSERT INTO seal VALUES (?)", (hmac.digest(key, b"state\0" + snap, "sha256"),))
    return snap


def provision(root, seal_key):
    """Offline genesis in an empty, trusted directory. No repair by reinitialization."""
    root = Path(root)
    root.mkdir()
    for name in ("witness", "app", "sink"):
        (root / name).touch(exist_ok=False)
    with transaction(root / "witness") as db:
        db.execute("CREATE TABLE state(epoch INTEGER,version INTEGER,total INTEGER)")
        db.execute("INSERT INTO state VALUES (1,0,0)")
        db.execute("CREATE TABLE seal(mac BLOB)")
        db.execute("""CREATE TABLE ledger(request TEXT PRIMARY KEY,approval TEXT UNIQUE,
                    scope TEXT,epoch INTEGER,version INTEGER UNIQUE)""")
        snap = reseal(db, seal_key)
    with transaction(root / "app") as db:
        db.execute("CREATE TABLE projection(snapshot BLOB)")
        db.execute("INSERT INTO projection VALUES (?)", (snap,))
    with transaction(root / "sink") as db:
        db.execute("CREATE TABLE applied(request TEXT PRIMARY KEY,amount INTEGER)")


def same(db, snap):
    if db.execute("SELECT snapshot FROM projection").fetchall() != [(snap,)]:
        raise Denied("state divergence")


def no_fault(point):
    pass


class Model:
    """Authenticators, clock, session and offline maintenance are trusted inputs."""

    def __init__(self, root, owner_key, client_key, seal_key, *, clock=time.time):
        if (any(type(k) is not bytes or len(k) != 32 for k in (owner_key, client_key, seal_key))
                or len({owner_key, client_key, seal_key}) != 3):
            raise ValueError("three separate test keys required")
        self.owner, self.client, self.seal = owner_key, client_key, seal_key
        self.root = Path(root)
        self.session = secrets.token_hex(24)
        self.clock = clock

    def _check(self, p):
        if (type(p) is not Packet or type(p.session) is not str or p.session != self.session
                or type(p.scope) is not str or p.scope not in ("read", "increment")
                or any(type(x) is not str or not re.fullmatch("[A-Za-z0-9_-]{1,64}", x)
                       for x in (p.request, p.approval))
                or any(type(x) is not int or not 0 <= x < 2**53
                       for x in (p.epoch, p.version, p.expires))
                or type(p.grant_mac) is not bytes or type(p.client_mac) is not bytes
                or not hmac.compare_digest(p.grant_mac, tag(self.owner, b"approve", p.fields()))
                or not hmac.compare_digest(p.client_mac, tag(self.client, b"client", p.fields()))):
            raise Denied("invalid session, scope or credential")

    @contextmanager
    def _locked(self, *, recovery=False):
        # Always acquire in witness -> app order. Publish the projection only
        # after witness commit. A crash between commits requires explicit repair.
        with transaction(self.root / "witness") as db, transaction(self.root / "app") as app:
            snap = sealed(db, self.seal)
            if not recovery:
                same(app, snap)
            yield db, app, snap

    def _publish(self, db, app, fault=no_fault):
        snap = reseal(db, self.seal)
        fault("before_commit")
        db.commit()
        fault("after_commit")
        app.execute("UPDATE projection SET snapshot=?", (snap,))
        same(app, snap)

    def execute(self, p, *, fault=no_fault):
        self._check(p)
        with self._locked() as (db, app, _):
            epoch, version, total = db.execute("SELECT epoch,version,total FROM state").fetchone()
            if p.epoch != epoch:
                raise Denied("stale epoch")
            if db.execute("SELECT 1 FROM ledger WHERE request=? OR approval=?",
                          (p.request, p.approval)).fetchone():
                raise Denied("consumed")
            if p.version != version:
                raise Denied("stale version")
            if not 0 <= self.clock() < p.expires:
                raise Denied("expired")
            db.execute("INSERT INTO ledger VALUES (?,?,?,?,?)",
                       (p.request, p.approval, p.scope, epoch, version + 1))
            fault("after_consumption")
            total += int(p.scope == "increment")
            db.execute("UPDATE state SET version=version+1,total=?", (total,))
            self._publish(db, app, fault)
        return total

    def status(self):
        """Test controller audit view. Never expose to an untrusted client."""
        with self._locked() as (_, _, snap):
            (epoch, version, total), ledger = json.loads(snap)
            return dict(epoch=epoch, version=version, total=total, consumed=len(ledger))

    def revoke(self, admin):
        if type(admin) is not bytes or not hmac.compare_digest(admin, self.owner):
            raise Denied("operator required")
        with self._locked() as (db, app, _):
            db.execute("UPDATE state SET epoch=epoch+1,version=version+1")
            self._publish(db, app)

    def recover_projection(self, admin, expected_head):
        """Offline, supervised repair only. Require a separately checked head."""
        if type(admin) is not bytes or not hmac.compare_digest(admin, self.owner):
            raise Denied("operator required")
        with self._locked(recovery=True) as (db, app, snap):
            if hashlib.sha256(snap).hexdigest() != expected_head:
                raise Denied("unexpected head")
            app.execute("DELETE FROM projection")
            app.execute("INSERT INTO projection VALUES (?)", (snap,))
            # Retire all previously signed packets, including unused ones.
            db.execute("UPDATE state SET epoch=epoch+1,version=version+1")
            self._publish(db, app)

    def reconcile(self, *, fault=no_fault):
        """Trusted dispatcher. Ledger is also an immutable outbox of committed effects."""
        with self._locked() as (db, _, _):
            requests = [r[0] for r in db.execute(
                "SELECT request FROM ledger WHERE scope='increment' ORDER BY version")]
            expected = dict.fromkeys(requests, 1)
            with transaction(self.root / "sink") as sink:
                before = dict(sink.execute("SELECT request,amount FROM applied"))
                if any(rid not in expected or amount != 1 for rid, amount in before.items()):
                    raise Denied("sink conflict")
                sink.executemany("INSERT INTO applied VALUES (?,1) ON CONFLICT(request) DO NOTHING",
                                 [(rid,) for rid in requests])
                actual = dict(sink.execute("SELECT request,amount FROM applied"))
                if actual != expected:
                    raise Denied("unexpected sink state")
            fault("after_delivery")
            return len(actual)
