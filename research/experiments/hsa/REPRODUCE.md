# CORE-008 · operator handoff

Status **BLOCKED** for independent reproduction. This is a ready-to-run
synthetic package. The implementers tested CPython 3.15.2 with SQLite 3.53.4
and CPython 3.11.15 with SQLite 3.53.1 on the same Windows host. Use another
host and a separately authorized operator. Review the [trust assumptions](TRUST.md)
and [predeclared controls](PROTOCOL.md) first.

## Acquisition and isolation

Obtain the expected revision or archive SHA-256 through a separate trusted
channel. Record it and verify the downloaded package before executing code.
For a Git checkout use the exact reviewed branch revision. Run from
`research/experiments/hsa` or the corresponding extracted package directory.
A detached archive contains all executable fixtures and the reference run.
Links to earlier proposals resolve in the repository. Use a fresh unprivileged
directory, local disk with working SQLite locks and space for disposable
files. No credentials, live network, paid calls, administrator privileges
or SDK required. After acquisition the run can stay offline.

### Windows PowerShell

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --require-hashes -r requirements.lock
.\.venv\Scripts\python.exe -B verify.py
.\.venv\Scripts\python.exe -B -W error run.py reproduction
.\.venv\Scripts\python.exe -B verify.py reproduction
.\.venv\Scripts\python.exe -B companion.py
```

### POSIX shell

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-index --require-hashes -r requirements.lock
.venv/bin/python -B verify.py
.venv/bin/python -B -W error run.py reproduction
.venv/bin/python -B verify.py reproduction
.venv/bin/python -B companion.py
```

Use an absent results directory on every run. Stop on any failed command.
The lockfile is deliberately empty of external dependencies. If the installed
interpreter lacks pip, use a clean standard-library interpreter with sqlite3
and omit the empty dependency installation. Do not regenerate the supplied
checksums to make a mismatch disappear. Verify the [SHA256SUMS](SHA256SUMS)
file against the independently trusted archive or Git tree. The verifier
checks the package, raw hashes and selected derived observations. It does
not authenticate an operator or protect against a malicious distributor.

## Acceptance and reporting

Expect 64 tests, all eight run controls true, diagnostic disposition
`PASS WITH LIMITATIONS`, and the final verification line

```text
Consistent synthetic run. 64 tests. CORE-006 FAIL. CORE-007/008 BLOCKED.
```

* Match the [reference observations](README.md), including both rollback
  failures, exact denial counts, 20 restored snapshots, loop confusion
  matrices and interrupted checkpoint counts. Inspect the redelivery case
  manually. The two sample reads should report the mock network and offline
  workers with the same synthetic project text.
* Timing, OS details, ephemeral credentials and thread ordering may vary.
  Child processes have 12-second timeouts. A timeout is a recorded failure
  to complete. Retain it before any separately labeled diagnostic rerun.
* Report operator independence, host distinction, runtime and dependency
  versions, observed revision, configuration, changes, timestamps, raw
  directory, checksums, expected versus observed counts and limitations.
  Use a pseudonymous identifier in any public record. Have the responsible
  reviewer decide disposition. A reproduced failure does not close a gate.

## Blocked historical experiments

Do not substitute reconstructed inputs for the originals. [registry.json](registry.json)
contains published hash references. The historical source gate expects
unaltered R06 bytes named `baseline.py` and the exact `test_r07.py` harness.
In a separate disposable sandbox after manual review, run
`python -B historical.py /path/to/pinned-directory`. A mismatch yields
`BLOCKED` with exit 2. When present it runs the copied harness with a
90-second limit. Inspect the two vulnerability demonstrations and raw output
regardless of process exit code. The no-argument form runs only the synthetic
reconstruction. The historical CORE-003 harness and core must both be
recovered and checked before executing their original repeated tests in
isolated batches. The original full stress timeout remains unresolved.
There is no automatic path from any diagnostic into CORE-007.
