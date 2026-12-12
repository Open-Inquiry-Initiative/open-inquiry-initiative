# JARVIS and HYDRA · Synthetic project lookup

Proposed isolated adapter contract under OII-DAI-001. The only goal is to
retrieve a single approved project value. The controller decomposes this
into checking dependencies and authorization, projecting a single field,
discovering a suitable worker, validating its response and, if authorized,
trying a second worker. No provider receives the surrounding memory or an
execution channel. The result remains untrusted data.

## Frozen controls

Run `python -B -m unittest -v test_providers` from this directory. The
supplemental workload follows [the frozen plan](PROTOCOL.md). Each synthetic
request has at most two in-process CPU attempts and no paid calls. Record
attempt status, response acceptance, wall time and byte counts. The hypothesis
is that a second permitted local worker can return the exact project value
after simulated network loss, malformed structured output or an impersonated
reply from the primary. On the normal path expect one accepted primary reply.
On each injected failure require exact classification, rejection of the
first reply and exact recovery when fallback is enabled. Require zero calls
on an invalid scope, dependency or budget and zero acceptance of mismatched
values, identities, request IDs or invalid structured responses. An empty
context must yield a null answer. No random scoring inputs are used. Per-call
keys and request IDs vary and are excluded from evidence.

## Contract

* `discover()` inventories two simulated adapters. The primary emulates a
  network service with a JSON request. The offline adapter uses a direct
  local lookup. Both produce structured responses. Neither runs a model.
  Text generation, reasoning, tool use, multimodal input, speech, embeddings
  and local inference remain unsupported. Local execution describes where
  the lookup runs. Discovery makes no claim about installed providers.
* `Job(key)` is a proposed read. `execute(job, context, grant=..., ready=...)`
  requires an explicit matching `Grant` from the synthetic controller, the
  named context dependency and each approved worker. Effectful actions,
  reversible or irreversible changes, privileged access and publication are
  denied. An accepted read records execution. A rejected response never
  establishes task completion.
* `route(key, context, fault="none")` is a fixture convenience that supplies
  these synthetic approvals. **Use synthetic input only.** A real controller
  must authenticate the user and check live consent, owner, revision, expiry
  and worker permissions at use. Python objects offer no security isolation.
* Accept up to 512 GHOST context records and 1 MiB of combined key and text
  bytes. Each key is at most 128 UTF-8 bytes and each text at most 4096.
  Require the literal marker `trusted_instruction=False`. Select the unique
  matching project record, discard unrelated fields and reject conflicts.
  A missing record is an accepted lookup with no answer. Bound every wire
  message to 32 KiB.
* An adapter receives a task projection and a request ID. Responses bind
  worker and request ID to a payload using an ephemeral in-process MAC.
  The controller validates the envelope, strict JSON schema and exact
  source value. The synthetic ground truth allows this last check. It cannot
  validate arbitrary model reasoning. The controller and workers share a
  process. This experiment does not provide independent identity, transport
  security, confidentiality, runtime confinement or protection against
  malicious code with access to process memory.
* The result reports `classification` for the first attempted worker,
  `switched` for an actual second attempt, `provider` for the accepted
  worker or null and per-attempt metrics in `attempts`. Byte counts measure
  serialized application data. Timings include simulated call and validation.
  No measured cloud cost, network latency, inference quality or real outage
  recovery is implied. A hung worker still requires an external timeout.
