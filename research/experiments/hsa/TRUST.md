# Authority, replay and failure boundaries

**CORE-006 remains FAIL.** [R07](../../proposals/OII-DAI-001-HSA-CORE-006-R07.md)
recorded accepted reads after a same-epoch restore and a ledger reset.
[R08](../../proposals/OII-DAI-001-HSA-CORE-006-R08.md) recorded seven diagnostics
with live rewind and re-signing failures. Neither original program was in the
pinned reports. The source gate in [historical.py](historical.py) compares
unmodified bytes with both published R07 hashes. Missing or changed files
return code 2 without executing them. Only run the pinned originals in a
disposable, isolated environment after inspection. A temporary directory
alone does not sandbox Python code.

The new [model](witness.py) is an independent **proposed diagnostic under
R08**. No original service was modified or qualified. The [comparison](test_witness.py)
uses an explicitly reconstructed read trace, then tests the assumption that
one state owner survives a client restore. The trace holds epoch 1 and request
sequence 1 constant, accepts the first read, denies immediate and reopened
duplicates, then reaccepts after restore and after direct sequence reset.
It does not reproduce R06 transport, authentication, OS boundaries or process
behavior. A hash-matched R07 reproduction is still required before modifying
the historical implementation.

## Contract and trust model

One synthetic operator, client, service instance and counter. No network
listener. The controller owns offline provisioning, revocation, recovery,
trusted time and three distinct ephemeral test keys. The fixture issuer signs
the exact tuple of session, epoch, request ID, approval ID, scope, absolute
expiry and expected version using separate approval and client HMACs. Only
the fixed scopes read and increment exist. A new Model creates a random
session. Revoke advances the epoch and version. A future real service would
also need authenticated human enrollment, trusted key custody, clock rollback
controls, audience and tenant binding, transport protection, lifecycle fencing
of old service instances and per-principal process isolation. Concurrent
service sessions are not globally invalidated here.

The witness owns the canonical ledger, version, epoch and counter. The
application database is a disposable projection of their entire logical
image. A seal authenticates modeled rows under the test key. It cannot
distinguish a properly sealed older image from a current image. No hardware
counter, trusted remote journal or separate recovery administrator was
established. Both databases and the synthetic recipient run under one OS
principal. A process with equivalent access can restore all of them, read
keys or bypass object boundaries. Only closed fixture files are restored.
The model assumes trusted schema, engine, code, clock, filesystem locking and
a surviving witness. It does not address hostile SQLite files or active
replacement under open connections.

1. Verify scope, session, field bounds, client proof and owner approval. Lock
   witness then projection with BEGIN IMMEDIATE. Compare the witness seal
   and complete projection before issuing an effect. Missing stores cannot
   auto-initialize. Check epoch, uniqueness, version and expiry inside the
   transaction. Each ledger row consumes one unique request and one unique
   approval. A read consumes both too.
2. Write the ledger row, version, counter and updated seal inside a single
   witness transaction. Its commit is the decision point. The application
   projection commits second. The gap is deliberately detectable. The two
   stores do not offer one distributed transaction. See [SQLite transaction
   semantics](https://www.sqlite.org/lang_transaction.html) and the [atomic
   commit assumptions](https://www.sqlite.org/atomiccommit.html). The tests
   inject process exits, without power loss or physical storage failure.
3. The ledger doubles as a synthetic outbox. A trusted dispatcher preflights
   the recipient and applies pending increments keyed by request ID inside
   a recipient transaction. An interruption after delivery can be retried.
   A conflicting or unknown receipt stops the batch. A restored recipient
   can lose its deduplication record. Irreversible effects outside such a
   contract require independent reconciliation and human review before retry.
   Do not infer exactly-once external execution.

## Recovery procedure

Stop dispatch on any discrepancy, timeout or unknown commit. Preserve the
files, logs, receipts and observed digests. Fence previous sessions. Have a
separate trusted operator establish the latest witness head and reconcile
recipient receipts. If the head cannot be established, keep execution blocked.
Never select a snapshot just because its MAC verifies. In the tests
`recover_projection(admin, expected_head)` models this decision and rebuilds
an existing projection, retiring old grants. In positive recovery controls
the expected digest is read from the assumed surviving fixture witness. It
is not independent evidence. The witness-only restore control uses a head
saved before the restore and refuses repair. Loss of the witness, its keys
or the projection schema requires supervised restoration outside this demo.
Reconcile committed request IDs before issuing fresh approvals. A missing
response never proves an operation was aborted.

## Adversarial results

See [raw observations](evidence/witness.json) and [test names](evidence/tests.txt).
Diagnostic success means an expected outcome was observed. A test that
expects a duplicate is evidence of failed protection.

| Cases | Observation | Property disposition |
|---|---|---|
| 00 | Reconstructed read repeats after rollback and reset | FAIL |
| 01–03 | Immediate, reissued ID, consumed approval and fresh-process repeat denied. Eight concurrent submissions yielded one commit. | PASS WITH LIMITATIONS |
| 04–05 | Same-epoch read and increment rewind, cross-epoch rewind and stale versions denied with intact witness | PASS WITH LIMITATIONS |
| 06–07 | Storage exception and exit 77 roll back. Exit 78 commits before projection. Divergence prevents execution until supervised repair. | PASS WITH LIMITATIONS |
| 08–11 | Expired credentials, wrong session, unavailable ledger, altered rows and unapproved repair denied | PASS WITH LIMITATIONS |
| 12 | Restoring witness, application and recipient allows a live repeat and a freshly signed repeat after restart | **FAIL** |
| 13–15 | Exit 79 after delivery survives three retries, malformed or privileged messages denied, 100 increments and repeats plus eight restart pairs | PASS WITH LIMITATIONS |
| 16 | Restoring the recipient alone allows a second recipient commit across histories | **FAIL** |
| 17–19 | Witness-only restore, invalid sink and malformed stored values denied | PASS WITH LIMITATIONS |

## Additional threats

| Boundary | Local check | Remaining risk |
|---|---|---|
| Authorization and publication | The read adapter rejects privileged, effectful and publication jobs. No credential is taken from model content. | All grants and worker identities are simulated. Direct in-process access remains trusted. |
| Injection and memory poisoning | Retrieved text has no dispatch path. Owner gates, provenance labels, expiry and version conflicts constrain retrieval. | An approved claim can still be false. A future reasoning model could misinterpret it. |
| Cross-user leakage and deletion | Owner mismatch and withdrawn consent deny reads. Destination grants start empty. | The host supplies identity. Old exports, plaintext copies, journals and backups need separate handling. |
| Worker impersonation and result substitution | Request-bound response authentication, strict schema and known-value checks reject injected faults. | One process holds all fixture keys. Arbitrary inference cannot be verified by a lookup comparison. |
| Resource exhaustion | Input sizes, record count, workers and retries are bounded. Child processes have timeouts. | Lifetime journal size, stalled callbacks and disk exhaustion require external quotas and supervision. |
| Dependency compromise and credential leakage | Offline standard library, package hashes, fresh test keys and no API credentials or secret-bearing output. | Interpreter, OS and checksum provenance remain trusted. A checksum supplied by a compromised publisher is insufficient. |
| Interrupted work and replay | Journal rejects stale overwrites, missing receipts and truncated JSON. No prose can advance a receipt. | Trusted single writer and event source required. The checkpoint store has no independent rollback protection. |

The original [CORE-006 five failures](../../proposals/OII-DAI-001-HSA-CORE-006.md)
remain open. A same-process component can still access disclosed data or
trusted test objects directly. This fixture is unsuitable for deployment.
