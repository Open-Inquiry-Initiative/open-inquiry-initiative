# SYNAPSE: DYSON — OII-SYN-EXT-DYSON-001
Authorized 2026-12-23. Status: specification; qualification pending.

## Purpose
Convert research outputs into independently evaluated improvements to agent knowledge, tools, workflows and eventually model weights. No automatic promotion of claims or self-modification of safety controls. CPU-first; maintain at least 25% free host RAM. Stop if telemetry unavailable.

## Artifact contract
Each artifact carries schema version, unique ID, source references and hashes, producer, timestamp, evidence class (observation, hypothesis, synthetic, verified, negative, unresolved), limitations, license, privacy classification, domain risk, parent IDs, reviewer and version. Verified status requires independent evidence, not agent consensus. Synthetic evidence cannot establish real-world claims.

## Promotion protocol
Ingest into quarantine; validate schema and provenance; classify risk; extract candidate methods; test against frozen held-out baselines; require independent review; publish immutable approved version; deploy to scoped agents; monitor regression; revoke and roll back dependent versions if invalidated. Keep untrusted retrieved content separate from instructions. No automatic model-weight updates.

## Qualification gates
| Gate | Acceptance evidence |
|---|---|
| DYS-001 | Schema validation accepts valid fixtures and rejects malformed artifacts |
| DYS-002 | Tampered hashes, missing sources and circular lineage rejected |
| DYS-003 | Held-out retrieval evaluation with relevance and source attribution metrics |
| DYS-004 | Independently reviewed method abstractions preserve assumptions and limits |
| DYS-005 | Frozen baseline, task splits, scoring and confidence calibration |
| DYS-006 | Quarantine and promotion tests prevent unauthorized propagation |
| DYS-007 | False claims and correlated agent consensus do not gain verified status |
| DYS-008 | Held-out cross-domain transfer improves preregistered metrics without unacceptable regressions |
| DYS-009 | Risk routing, privacy, access controls and expert review tested |
| DYS-010 | Version pinning, revocation and rollback demonstrated |
| DYS-011 | Independent operator reproduces results from clean checkout |
| DYS-012 | Reviewed public report, code, licenses, limitations and reproducibility instructions |

All gates pending execution. A published charter does not pass a gate.

## Pilot
ECHO:GATEWAY synthetic RF localization tasks: ordinary transmitter, multipath, receiver artifact, injected source. Compare baseline and feedback-enabled agents on held-out scenarios; report localization error, false anomaly rate, abstention and calibration. Do not treat viral claims or synthetic fixtures as verified observations.

## Domain boundaries
Biomedical work begins with public literature and benign computational benchmarks. No clinical deployment, autonomous wet-lab execution, pathogen engineering or human experimentation. Require appropriate domain experts, biosafety, ethics, privacy and regulatory review before higher-risk work. Reverse engineering requires lawful authorization and security boundaries.

## Integration
SYNAPSE orchestrates feedback; AXIOM/VERITAS qualify provenance; CRUCIBLE challenges results; CODEX preserves artifacts; BABEL proposes questions; CONSTELLATION supports collaboration; WATCHTOWER executes bounded jobs; Reality OS visualizes lineage. Interfaces are proposed, not verified integrations.
