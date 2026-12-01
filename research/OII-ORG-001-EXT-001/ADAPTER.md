# Proposed Hydra classification worker interface

**Version** 0.1. **Scope** Offline classification on synthetic sequences or approved archived feature replays. Live hardware registration requires a future qualified profile and separate approval.

## Request and grant

Use strict JSON with unknown and duplicate fields rejected. Pin a shared canonical serialization before runtime deployment. Identifiers are bounded strings, and digests are lowercase 64-character SHA-256 values.

| Request field | Type and meaning |
| --- | --- |
| version, id, capability | Exact version, idempotency key and allowlisted capability `sequence-classification`. |
| input | Evidence kind `simulated` or `recorded_replay`, approved artifact SHA-256, input schema digest, and unique record IDs. The referenced schema fixes units, order, finite ranges and record count. |
| verification | Pinned intended-task digest, class vocabulary digest, verifier identifier and calibration policy digest. |

The orchestrator issues a separate grant containing request digest, worker allowlist, operator authorization, maximum attempts and timeout in milliseconds. Enforce size limits and allowlist asset resolution before accessing the payload. Reject expired or mismatched grants. Use a monotonic timer per attempt. A timeout expires the attempt, and a late output cannot be committed. Any eligible fallback uses the same task and verifier with an independently authorized worker. Cache only accepted receipts keyed by immutable request and verifier digests. Reject conflicting content under the same request ID.

## Receipt and verification

| Receipt field | Type and meaning |
| --- | --- |
| version, request_sha256, attempt_id, status | Exact version, task binding, unique attempt and enum `completed`, `abstained`, `timeout`, `blocked`, `failed`. |
| predictions | On completion only, one row per input ID with an allowlisted class and uncertainty. Uncertainty is either a calibrated probability for the emitted class with calibration artifact digest or null with a reason. |
| provenance | Worker/config digest, encoder/readout digests, input and evidence kind, environment/recording group reference, and digests of emitted artifacts. |
| timing_ms, reason | Nonnegative elapsed milliseconds. Required bounded reason code for non-completion. |

The dispatcher independently checks schema, hashes, ordering, class domain, evidence kind, worker eligibility and freshness. The verifier also checks profile-specific held-out evidence and calibration/abstention criteria. An integrity check alone says nothing about whether an unseen prediction is correct. On missing evidence, drift, ambiguous scores, unknown calibration required by policy, failed verification or unavailability, abstain or block. Record the reason and await authorized fallback or review. Preserve simulation and recorded replay provenance through fallback. A late or stale result cannot overwrite an accepted receipt.

This design follows the existing local worker protocol's versioned task, separate grant, bounded attempts and verifier-checked receipt. Compatibility means a proposed mapping. The current geometry capability and its existing runtime field validators require a separate versioned capability profile and conformance tests before accepting this contract.
