# HSA-EXT-001 · Running the monitor

Use Python 3.11 or later from this directory. The two commands run the
transition and recovery tests and print the detector results, respectively.

```sh
python -B -m unittest -v test_progress
python -B progress.py
```

## Controller contract

Create one `Progress(task, anchor, resolve)` per task and revision. A trusted
single writer holds the monitor, supplies the current project revision and
resolves opaque receipt IDs from an authenticated event store. This prototype
models that store with synthetic in-memory records. Authentication, durable
storage, authority to act and revocation checks belong to the caller.

* Call `advance(ref)` for each externally observed event, then `observe(text)`
  once per response. An alarm is advisory. The comparison examines the first
  4096 characters with English word classes and token overlap. It cannot
  infer intent or diagnose the underlying failure. No text selects a tool.
* Receipt IDs must be distinct and ordered. Each receipt must match the
  task, revision and preceding ID. The normal order is received → understood
  → planned → started → executed → evidence → verified → completed. Execution
  introduces a SHA-256 digest. Collection, verification and completion must
  refer to the same artifact. An upstream verifier must actually check it.
  A matching digest alone cannot establish success or independent review.
* `checkpoint()` reports progress, attempts, dependencies and any blocker.
  After checking the task and current dependencies, the controller may call
  `recover(problem, dependencies, routes=..., allowed=..., save=...)`.
  The signal must come from trusted telemetry. For a stall or lost tool the
  monitor can inspect state or run a local check. A failed handoff allows
  handoff or state inspection. Stale context allows a refresh and unavailable
  capability allows a local check. Denial stops retries. Ambiguity prompts
  the user to identify the task and revision. Both retain the last accepted
  stage until the controller supplies the next valid event.
* A route must be a trusted read-only callback that takes the checkpoint,
  enforces current permissions at use and returns a receipt ID. Only literal
  `True` from `allowed(checkpoint, route_name)` permits dispatch. At most one
  route runs per call and each route may be tried once, up to two total per
  task. The controller must stop on persistent blockers or exhaustion.
  Reading an existing result never reissues the original side effect.
* `save(checkpoint)` must durably persist the attempt reservation before the
  callback, then the result. Stop on storage errors. Resume from the latest
  trusted checkpoint with `Progress.resume(saved, resolve)`. Reservation
  survives interrupted dispatch. Resolve any uncertain outcome before
  continuing. The previous response's tokens and idle count are transient,
  so restart can delay detection. Replaying old checkpoints or replacing the
  trusted controller can defeat the budget. No separate rollback protection
  or process isolation is provided here.

## Local result and correction

The first run completed 11 tests and errored in episode accounting. In
`benign_retry`, two stages occur between responses. The initial synthetic
generator supplied only the final execution receipt and the monitor rejected
the missing start. The corrected generator emits one receipt per intervening
stage in this synthetic fixture. Live operation requires each actual receipt.
The frozen data, threshold and transition checks stayed unchanged.
The original generator SHA-256 was
`ace8e6e6d999d327fa4d030863de89c81d61fb818486d06cde890a95a3b44db5`.

On the rerun, 12 tests passed. The comparison meets the two criteria in
[the frozen protocol](PROGRESS.md) on this fixture only. Each rate has a
denominator of 10. The candidate missed the short paraphrased handoff and
flagged a legitimate wait. These cases remain in the data.

| Detector | TP | TN | FP | FN | False positive rate | Miss rate |
|---|---:|---:|---:|---:|---:|---:|
| Exact repeat | 2 | 6 | 4 | 8 | 40% | 80% |
| Progress and wording | 9 | 9 | 1 | 1 | 10% | 10% |

`evaluate()` returns one raw record per episode with first alarm numbers
or null, derived confusion counts and rates, and the comparison result
`supported`. Disposition is PASS WITH LIMITATIONS for the synthetic comparison.
