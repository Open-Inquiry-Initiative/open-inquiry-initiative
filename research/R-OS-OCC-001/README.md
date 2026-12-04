# R-OS-OCC-001 — Operational Command Center

**Charter v1 · November 28, 2026 · Authorized engineering workstream**

**Parent program.** Reality OS and Open Inquiry Initiative research operations.

**Objective.** Give reviewers a single point of entry in the Reality OS Observatory for worker completion reports, reproducible evidence, gate dispositions, and pending human decisions. Accept provider-independent manifests from research and engineering workers, including Hydra and repository-backed dispatches.

**Hypothesis.** A common handoff schema and persistent review queue can reduce the number of separate chats and checkpoints an operator must open while preserving provenance, negative results, and human control. Compare against the existing manual review flow. Measure the number of source surfaces opened, dispositions completed, and missing or mismatched evidence surfaced. Operator time savings and independent reproduction remain to be measured.

**Prior work and baseline.** The public OII Observatory publishes a read-only research view. The Reality OS Observatory prototype demonstrated room navigation and disconnected evidence handling. Morning, daytime, overnight and end-of-day checkpoints provide repository and local evidence pins. OCC extends those interfaces. [Public Observatory](https://talos-labs-documents.github.io/observatory/)

| Gate | Acceptance target |
| --- | --- |
| G00 Infrastructure inventory | Identify canonical Observatory, Hydra, checkpoint, repository, and governance boundaries. Record source limitations. |
| G01 Completion manifest | Validate a versioned, provider-independent schema with immutable run and gate identity, execution outcome, provenance, and artifact hashes. |
| G02 Evidence ingestion | Verify supported Codex access and use repository manifest handoff for repeatable runtime ingestion. Preserve original records and safely handle retries and conflicts. |
| G03 Observatory | Reach the review queue from the Operations terminal. Keep reported execution, evidence integrity and review disposition visible. |
| G04 Human review | Authenticate and persist review decisions, record rationale, and require evidence before qualification. Consequential actions follow their existing approval paths. |
| G05 Persistence and security | Demonstrate isolated end-to-end use, rejection of unauthorized writes, restart and recovery. Record the remaining production and independent verification requirements. |

**Evidence and release.** Preserve scoped test results, release holds, failures, missing evidence and versioned source references. Publish responsibly cleared material under OII standing authorization and OII-EPI-001. Operational records, private conversations, credentials and unreleased artifacts stay in access-controlled storage. Production deployment and sensitive disclosure retain their existing approvals. [Standing authorization](../../governance/standing-research-authorization-2026-11-27.md) · [OII-EPI-001](../../governance/OII-EPI-001.md)
