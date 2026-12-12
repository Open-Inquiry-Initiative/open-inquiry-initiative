# GHOST owner-controlled memory and portable continuity

This proposed HSA-002 and HSA-008 experiment also exercises parts of HSA-004
and HSA-009. It extends the [CORE-001 toy baseline](../../proposals/OII-DAI-001-HSA-CORE-001.md)
with a local SQLite store and a vendor-independent JSON interchange format.
It uses fabricated records only. The CORE-007 hold remains in effect.

## Run the controls

From this directory, use Python 3.11 or newer with SQLite and no third-party
packages. The commands create disposable databases.

```sh
python -B -W error -m unittest -v test_ghost
python -B -c "import ghost,json; print(json.dumps(ghost.reload_trials(), indent=2))"
```

The [protocol](PROTOCOL.md) requires 20 exact restorations with no imported
permissions. Each trial creates a new identity and synthetic project step,
exports a canonical snapshot, restores to an absent file, checks for empty
context, grants the destination access to that step, closes and reopens the
file, then compares the full export and retrieved step. The owner and time
are fixed per trial. The trial index determines the input without randomness.
The SHA-256 identifies the source bytes. Timing in nanoseconds covers import,
the local grant, reopen and comparison. Unit tests separately check direct
read denial before a grant, bad inputs, stale data, deletion, conflicting
writes, isolation and the historical export limitation below.

## Trust and control

The host authenticates the human, isolates the database path and supplies a
trusted clock. Each file holds one owner and one companion. An owner name
checks for an accidental mismatch. Anyone able to impersonate the host, call
the console as the owner, change the system clock or edit the database is
outside this boundary. Treat the entire Ghost object as privileged. Never
give an untrusted component access to it or to the snapshot file.

Only the owner console may grant, revoke, correct, export, suspend, resume,
delete or terminate. A grant is specific to the layer and key and covers
local storage and retrieval. Use a project-qualified key for each project.
`context()` returns all currently permitted conversational records. If an
adapter needs less, send only specific `read()` results. No grant permits
transmitting data to a provider, executing a tool, modifying the model or
publishing information. Those decisions need a separate authority.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from ghost import Ghost

with TemporaryDirectory() as temp:
    g = Ghost.create(Path(temp) / "ghost.db", "example-owner", "example-id")
    try:
        g.grant("project", "demo/step")
        g.put("project", "demo/step", "review trial 3", expected=0,
              source="synthetic owner", kind="remembered_fact", confidence=0.9)
        print(g.read("project", "demo/step"))
        snapshot = g.export()
        g.revoke("project", "demo/step")
        assert g.context() == []
    finally:
        g.close()
```

Reopen using `Ghost(path, owner)`. Each update names the expected version.
Zero identifies a fresh slot. On `Conflict`, inspect the current value and
provenance, let the human choose a correction, then write against that
version. `version(layer, key)` also works on an empty, regranted slot.
Changes replace previous content and increment the version. There is no
automatic merge or historical copy in the active store.

| Layer | Default and maximum TTL | Conversation | Export |
|---|---:|---|---|
| working | 15 minutes | yes | no |
| session | 1 day | yes | no |
| project | 90 days | yes | yes |
| long_term | 365 days | yes | yes |
| knowledge | 30 days | yes | yes |
| execution | 30 days | no | no |
| authorization | 30 days | no | no |
| audit | 90 days | no | no |

History layers hold owner-visible annotations only. They cannot authorize an
action or provide independent audit evidence. Each value carries a source,
version, timestamp and expiry in Unix seconds, confidence between zero and
one, and a caller-supplied kind of `remembered_fact`, `inferred_preference`
or `generated_hypothesis`. These labels do not validate truth. All retrieved
values carry `trusted_instruction=False`. The store has no tool dispatcher.
Downstream code must keep text separate from control messages. The hostile
document test only checks the behavior of this store.

## Transfer and recovery

1. The owner exports only permitted, unexpired portable records. Preserve
   the exact UTF-8 bytes. Schema 2 contains `schema`, `identity`, `owner` and
   `records`. Records use the fields above plus `layer`, `key` and `text`.
   Record order is layer then key. Snapshot size is limited to 1 MiB and
   each text value to 4096 UTF-8 bytes. No permissions or sessions travel.
2. Supply the owner-approved current SHA-256 through a trusted channel.
   Verify it against the authoritative source before recovery. Recomputing
   the digest from received bytes alone cannot authenticate them. The local
   harness simulates both endpoints. The transfer channel needs separate
   confidentiality protection.
3. Call `Ghost.restore(new_path, owner, snapshot, approved_sha256=digest)`.
   An existing destination is refused. Duplicate keys, invalid lifetimes,
   unknown fields, foreign owners and unsupported versions reject the
   package. A proposed schema 1 fixture lacks kind and confidence. Import
   classifies those values as hypotheses with zero confidence. Schema 1
   has no claim to historical compatibility with another product.
4. Review the source inventory and grant each approved key on the receiving
   device. A rejected or interrupted restore must leave the original
   untouched. If initialization left an incomplete destination, quarantine
   that file and retry to a fresh path from trusted bytes.

The desktop, mobile, browser and offline use case is transfer of a minimal
JSON document. Only local file pairs and SQLite reopen were exercised. No
real device, synchronization service, model, browser runtime or spatial SDK
was involved. Continuity means recovering selected data and configuration.
It makes no claim about consciousness or experience.

## Owner controls and known failures

* `revoke` blocks future reads and writes while retaining content. `delete`
  clears the active value and withdraws the grant. Key and version remain
  to reject stale edits. Keep sensitive data out of key names.
* Retrieval excludes expired and future-dated records immediately.
  `purge()` clears expired bodies and grants. Call `purge(end_session=True)`
  at each logical session boundary to drop working and session entries.
  Closing a connection alone preserves these until expiry or explicit purge.
* `suspend()` blocks conversation, edits and new grants across connections.
  Owner export, removal, resumption and termination remain available.
  `terminate(confirm=g.identity)` irreversibly removes active records and
  profile identifiers and disables that file.
* **Negative control.** Old plaintext exports survive deletion. Reapproving
  the old digest and granting access again recovers that data. Review and
  withdraw obsolete backups separately. There is no independent monotonic
  state, forensic erasure guarantee, encrypted storage, remote revocation,
  or defense against rollback of all trusted state. A same-host rerun
  cannot satisfy CORE-008.
