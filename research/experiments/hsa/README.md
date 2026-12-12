# GHOST–JARVIS · bounded research diagnostics

**CORE-006 remains FAIL. CORE-007 integration is held. CORE-008 is pending.**
This package tests synthetic fixtures on one host. The read-only companion
can reconstruct a permitted project step after a restart and switch between
two simulated workers. The separate counter experiment shows exactly when
rollback protection fails. Neither component is ready for deployment.

[Architecture](ARCHITECTURE.md) · [Dependency graph and registry](registry.json)
· [Trust model and recovery](TRUST.md) · [Run manifest](evidence/manifest.json)
· [Raw test results](evidence/tests.txt) · [Independent reproduction](REPRODUCE.md)

## What changed

The [supplied R07 record](../../proposals/OII-DAI-001-HSA-CORE-006-R07.md)
at `34af21ed419332ffb341ece8f11972d28251937c` is the immediate parent of
the [R08 report](../../proposals/OII-DAI-001-HSA-CORE-006-R08.md) at
`cc1e71ab838704e26c4c2ce90e2a156b1bd3195c`, the public baseline inspected here.
The original source and harness were not recovered. Exact R07 reproduction
and historical remediation remain blocked. The new diagnostic models the
reported traces separately. Neither earlier report has been edited.

The [joint proposal](../../proposals/OII-DAI-001-HSA.md) and [Phase I
protocol](../../proposals/OII-DAI-001-HSA-PHASE-I.md) define the scope.
The [frozen plan](PROTOCOL.md) and [loop comparison](PROGRESS.md) are in
commit `c64d6394984226ba470eb97754219e50e5c9c67a`. The [supplement](SUPPLEMENT.md)
adds interruption controls and regression cases. Reference source tree
`f38cd3dea53e9e7bf50bbae84bf6ccac4b4b9686` belongs to the implementation
commit `c35ac2639de5d8bbd711588e376c75c6523cab14`. The run manifest pins the
actual source and fixture bytes. The GitHub commits preserve the locally
tested trees and differ in commit metadata.

## Findings on CPython 3.15.2

64 of 64 test cases reached their expected outcomes. Several deliberately
confirm failures. All raw observations, environment, configuration, timings
and input hashes accompany the [manifest](evidence/manifest.json).

| Experiment | Control and observation | Disposition |
|---|---|---|
| CORE-006-R07 reconstruction | [Read 1](evidence/reconstruction.json) denied immediately and on reopen, accepted again after restore and sequence reset | FAIL for modeled rollback |
| CORE-006-R08 proposed witness | [20 controls](evidence/witness.json). With witness intact, one of eight concurrent duplicates committed. 100 sequential requests and eight restart pairs each committed once. All 108 repeats denied. | PASS WITH LIMITATIONS |
| All-state and recipient rewind | Live repeat, freshly re-signed repeat and independent recipient redelivery observed | FAIL |
| HSA-002 and HSA-008 | [20/20 exports](evidence/reloads.json) restored exact approved data with no inherited grants. Already disclosed copies remain recoverable. | PASS WITH LIMITATIONS |
| Companion continuation | [Two scoped reads](evidence/companion.json) completed on different mock routes. Revocation during display is covered by a regression. | PASS WITH LIMITATIONS |
| HSA-EXT-001 | [20 labeled episodes](evidence/loops.json). Exact-text baseline missed 8/10 loops and flagged 4/10 non-loops. Task-aware monitor missed 1/10 and flagged 1/10. | PASS WITH LIMITATIONS |
| Supplemental CORE-003 session workload | [896 advancing turns](evidence/sessions.json), 128/128 exact final histories, 16 interrupted saves recovered, no false stalls. Median interrupted recovery 5.91 ms. | PASS WITH LIMITATIONS |
| Supplemental CORE-003 lookup workload | 64/64 persistent recalls versus 0/64 each for constant, stateless and disabled controls. 192/192 first-route classifications correct. All 144 injected failures switched. | PASS WITH LIMITATIONS |
| Original CORE-003 stress | Prior 25-second timeout unresolved. Original core and harness missing. | BLOCKED |
| Original CORE-006, independent reproduction and SDK integration | No equivalent full baseline rerun, separately controlled witness, independent operator or independent host. | FAIL for CORE-006, BLOCKED for CORE-007 and CORE-008 |

The monitor missed the failed handoff and incorrectly flagged a slow worker.
The candidate has extra telemetry. The hand-written English episodes give no
estimate of real conversation error rates. The reported interaction pattern
motivated the experiment. Its cause remains unknown.

## Methods and interfaces

* [GHOST](GHOST.md) uses an owner console and portable JSON. [Companion](COMPANION.md)
  shows remembered facts, preferences, hypotheses and uncertainty. Run
  `python -B companion.py` to inspect the text fallback without a network.
* [Progress](PROGRESS-API.md) requires linked receipts. [Journal](sessions.py)
  reopens after the third advancing stage of every task. Every eighth task
  rolls back an uncommitted save and replays the missing record from the
  trusted source. This is an injected exception. The distinct witness tests
  also terminate actual child processes.
* [Mock adapters](PROVIDERS.md) process no real requests. [Workload](workload.py)
  uses seed 60208, 256 unique project keys and 64 sampled lookups per arm
  with shuffled submission order. Each round has four CPU worker slots.
  The constant control returns nothing. Stateless has no history. Disabled
  opens a store without retrieving. Persistent reloads all 256 rows and
  projects the selected one. The expected answer is unavailable to controls
  by construction. This is a retrieval check, with no unaided human or model
  quality inference. Synthetic fault order cycles through normal, network
  loss, malformed reply and impersonation. Each routed job has two attempts
  at most. [Raw tasks](evidence/tasks-00.jsonl) continue through shard 07.
* Persistent service latency was 10.28 ms median, 14.54 ms p95 and 16.64 ms
  p99. Quantiles use nearest rank above the median. Peak observed queue
  count was 4 including work awaiting dispatch. The lookup run used 2.047
  CPU seconds over 2.390 elapsed seconds including setup and cleanup, with
  661,504 peak Python-traced bytes. These are neither whole-host utilization
  nor peak RSS. GPU use was unnecessary and unsampled. Timings include
  instrumentation. The offline mock validated 144/144 fallback replies.
  The primary accepted 48/192 attempts under the fixed fault schedule.
  No live API, cost, network or inference performance was measured.

## Adverse findings during development

The first loop scorer attempted to skip intervening stages on a fixture.
The state machine correctly rejected it. The corrected scorer emits ordered
receipts for all stages reached between messages. Labels and thresholds
were unchanged. The first display implementation exposed a synthetic name
revoked while reading style. The corrected version rechecks all displayed
records together. The store cannot recall already delivered copies.
The initial dispatcher inserted a row before detecting an unexpected sink
entry. It now validates and applies the entire batch in a recipient transaction.
An invalid binary witness value initially raised a serialization error. It
now takes the denial path. The affected cases were rerun. Original failures
remain relevant to qualification. No independent certification, real
integration or claim of human benefit is made.
