"""Local research ledger. Caller supplies trusted principal and signing key."""
import hashlib
import hmac
import json
import re
import sqlite3

ZERO = "0" * 64

def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

class Ledger:
    def __init__(self, path, key):
        if len(key) < 32:
            raise ValueError("Use at least 32 bytes of key material")
        self.key = key
        self.db = sqlite3.connect(path, timeout=30)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL,
                author TEXT NOT NULL, scope TEXT NOT NULL,
                body TEXT NOT NULL, mac TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON events
            BEGIN SELECT RAISE(ABORT, 'append only'); END;
            CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON events
            BEGIN SELECT RAISE(ABORT, 'append only'); END;
        """)

    def seal(self, seq, previous, body):
        return hmac.digest(self.key, encode([seq, previous, body]).encode(), "sha256").hex()

    def append(self, actor, records, *, sources=None):
        """Append atomically. Exact retries reuse the previous sequence number."""
        author, origin = actor
        if not author or origin not in {"human", "ai"}:
            raise PermissionError("Unrecognized principal")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            seq, mac = self.head()
            positions = []
            for record in records:
                event = {**record, "author": author, "origin": origin}
                self.validate(event)
                if event["class"] == "evidence":
                    digest = event["source_sha256"]
                    source = (sources or {}).get(digest)
                    if not isinstance(source, bytes) or hashlib.sha256(source).hexdigest() != digest:
                        raise ValueError("Evidence source missing or digest mismatch")
                body = encode(event)
                existing = self.db.execute(
                    "SELECT seq,body FROM events WHERE id=?", (event["id"],)
                ).fetchone()
                if existing:
                    if existing[1] != body:
                        raise ValueError("Conflicting event ID")
                    positions.append(existing[0])
                    continue
                seq += 1
                mac = self.seal(seq, mac, body)
                self.db.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",
                                (seq, event["id"], author, event["scope"], body, mac))
                positions.append(seq)
        return positions

    def validate(self, event):
        required = {"id", "kind", "class", "scope", "consent", "license",
                    "text", "deps", "uncertainty", "author", "origin"}
        optional = {"source_sha256", "result"}
        if required - event.keys() or event.keys() - required - optional:
            raise ValueError("Invalid event fields")
        if any(not isinstance(event[k], str) or not event[k].strip()
               for k in ("id", "text", "license", "consent")):
            raise ValueError("Missing attribution metadata or content")
        if event["scope"] not in {"private", "shared"}:
            raise ValueError("Invalid scope")
        if event["scope"] == "shared" and event["consent"] != "share":
            raise PermissionError("Sharing requires consent")
        if event["kind"] not in {"contribution", "hypothesis", "experiment", "outcome", "association"}:
            raise ValueError("Invalid kind")
        if event["class"] not in {"evidence", "inference", "speculation"}:
            raise ValueError("Invalid epistemic class")
        if event["kind"] == "association" and event["class"] == "evidence":
            raise ValueError("Associations are advisory")
        if event["class"] == "evidence" and (
            event["origin"] != "human"
            or not re.fullmatch("[a-f0-9]{64}", event.get("source_sha256", ""))
        ):
            raise PermissionError("Evidence requires human attestation and a source digest")
        if not isinstance(event["uncertainty"], (int, float)) or not 0 <= event["uncertainty"] <= 1:
            raise ValueError("Uncertainty must be between zero and one")
        if event["kind"] == "outcome" and event.get("result") not in {"positive", "negative", "inconclusive"}:
            raise ValueError("Outcome requires a result")
        deps = event["deps"]
        if not isinstance(deps, list) or any(not isinstance(dep, str) for dep in deps):
            raise ValueError("Invalid dependencies")
        kinds = set()
        for dep in deps:
            entry = self.db.execute("SELECT author,scope,body FROM events WHERE id=?", (dep,)).fetchone()
            if entry is None or (entry[1] == "private" and (
                entry[0] != event["author"] or event["scope"] == "shared"
            )):
                raise PermissionError("Unavailable dependency")
            kinds.add(json.loads(entry[2])["kind"])
        expected = {"experiment": "hypothesis", "outcome": "experiment"}.get(event["kind"])
        if expected and expected not in kinds:
            raise ValueError(f"Requires an earlier {expected}")

    def head(self):
        return self.db.execute("SELECT seq,mac FROM events ORDER BY seq DESC LIMIT 1").fetchone() or (0, ZERO)

    def verify(self, checkpoint=None):
        seq, mac = 0, ZERO
        for row in self.db.execute("SELECT * FROM events ORDER BY seq"):
            position, event_id, author, scope, body, tag = row
            expected = self.seal(position, mac, body)
            if position != seq + 1 or not hmac.compare_digest(tag, expected):
                raise ValueError(f"Integrity failure at {position}")
            event = json.loads(body)
            if (event_id, author, scope) != (event["id"], event["author"], event["scope"]):
                raise ValueError(f"Index integrity failure at {position}")
            seq, mac = position, tag
        if checkpoint is not None and (seq, mac) != tuple(checkpoint):
            raise ValueError("Checkpoint mismatch")
        return seq, mac

    def page(self, actor, as_of, after=0, limit=200):
        if not 1 <= limit <= 200:
            raise ValueError("Page size outside supported bounds")
        return [{"seq": seq, **json.loads(body)} for seq, body in self.db.execute(
            """SELECT seq,body FROM events WHERE seq>? AND seq<=?
               AND (scope='shared' OR author=?) ORDER BY seq LIMIT ?""",
            (after, as_of, actor, limit)
        )]
