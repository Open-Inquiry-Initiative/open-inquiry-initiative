# OII-MIR-001 — Mathematical Instrument Recovery, Verification and Integration

Approved 2026-12-12. Status: charter only; canonical registry reconciliation and experimental qualification pending.

## Scope
Recover reusable mathematical instruments from human and AI research. Cross-link KDF, GDO, KSI, HYDRA, QFD, GHOST and Reality OS. Candidate upstream: https://github.com/openai/math (inventory, revision and license must be independently checked before ingestion). No headline proof is accepted by this charter.

## Workstreams
- MIR-001 inventory and provenance
- MIR-002 claim extraction
- MIR-003 lemma/operator extraction
- MIR-004 dependency graphs
- MIR-005 Lean inspection
- MIR-006 natural-language/formal equivalence
- MIR-007 independent symbolic verification
- MIR-008 numerical falsification
- MIR-009 implementation and benchmarks
- MIR-010 cross-project integration
- MIR-011 Mathematical Observatory
- MIR-012 corrections and independent reproduction

## Pilot matrix
| Candidate | Target | First gate |
|---|---|---|
| Arithmetic tensor geometry | GDO/ATG | Exact statement, definitions and dependencies |
| Fourier complexity | HYDRA/HAR | Algorithm and computational model; compare baseline |
| Navier–Stokes | KSI | Match domain, forcing, regularity and quantifiers between statements |
| SAT complexity | HYDRA | Verify assumptions and worst-case bounds |
| Smooth 4D topology | QFD/DER | Identify exact conjecture and proof dependencies |

All candidates are unqualified until exact upstream artifacts are pinned. CPU-first; begin with one pilot, no bulk imports. Record source URL, revision, hash, license, claim, assumptions, dependencies, commands, environment, controls, results and limitations. Inspect formal axioms and statement equivalence; compilation alone is insufficient. Numerical tests cannot prove universal theorems. Preserve negative results. Require independent reproduction before integration; no readiness or theorem-resolution claims without evidence.

## Codex handoff
Reconcile this charter with canonical registry and existing ATG work. Inspect upstream metadata and license; select one accessible pilot and pin its source. Produce claim/equivalence matrix and a bounded verification plan before expensive runs. Use existing governance, no automatic promotion, stop on missing provenance or exhausted compute. Propose discovery briefing integration without duplicating scheduled tasks. Report commit, evidence paths, commands, limitations and remaining gates.
