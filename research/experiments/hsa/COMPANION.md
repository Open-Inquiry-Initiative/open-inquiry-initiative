# Read-only project continuation

This proposed synthetic demonstration connects the [owner console](GHOST.md),
the simulated provider router and the [progress monitor](PROGRESS-API.md).
Run `python -B companion.py` and `python -B -m unittest -v test_companion` in
this directory. A disposable setup grants individual slots and records an
owner-selected display name, response style and project step. The demo
reopens the store before asking for that step.

## Acceptance checks

An exact owner, companion identity, project key and revision must produce
the original step, its uncertainty label and a receipt chain through
completion. Compare an ordinary read with simulated network failure.
Only the selected project row may reach the router. A complete router
outage permits one freshly authorized offline attempt. If both reads fail,
return a blocked checkpoint. Ambiguity, stale context, suspension,
revocation and substituted results must yield no recalled text or completion.
No continuation may write memory or act on a retrieved instruction.

## Interface and limits

Call `continue_project(g, Request(owner, identity, key, revision))` from a
trusted controller with an authenticated Ghost handle. Supply the current
request from a trusted project selector. A bare continuation has no default
project. Profiles use optional long-term keys `companion/name` and
`companion/style` with styles `brief` or `detail`. The project record is
the durable continuation state. Each invocation is a new read task.

The result includes a plain-text display, task checkpoint and retry
checkpoints. Completed reads also return receipts and evidence. Blocked
reads withhold answer digests. Only the local controller creates receipts. The SHA-256
binds the UTF-8 answer to the request anchor. Verification compares the
answer with a fresh permitted local record. It establishes agreement with
stored text only. It cannot establish factual truth, human approval of an
action, provider authenticity or independent reproduction.

Treat the display and evidence as sensitive. An initial test revealed that
revoking the name while reading the style could leave the revoked name in
the response. The final check now validates the project and every preference
used to render the display together in a single SQLite read transaction.
Changes, expiry or revocation observed there withhold the response. Missing
preferences use defaults. A change after that snapshot can still race delivery.
Revocation cannot invalidate a copy already returned.
The checks assume an honest host, trusted local storage and a
single controller. There is no atomic remote disclosure barrier. The
retry journal lasts for one call and supplies no crash recovery. Providers
are in-process fixtures only. No live model, device, SDK or tool runs.
