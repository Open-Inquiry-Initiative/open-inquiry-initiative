# OII knowledge infrastructure prototype

R-OS-KSE-001 and OII-HDS-001 have open GitHub charters. This package records a local computational checkpoint with synthetic data. [Knowledge substrate charter](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/issues/19) · [Discovery study charter](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/issues/20)

## Reproduce

Run from this directory with Python 3.11 or later.

```powershell
python -B -m unittest -v
python -B scale.py
python -B hds.py
python -B observatory.py
```

Open the printed loopback URL. The timeline selects a ledger sequence. Layouts include cluster, projected sphere, wheel and table. Cross-page links are listed in the record inspector. The browser displays up to 200 records per page. Run `python -B browser_smoke.py` with Edge installed to check the initial rendering, negative result and historical API. The test accepts an `EDGE_BINARY` environment variable.

## Discovery and reuse

| System | Evidence examined and disposition |
| --- | --- |
| Mindcorpus MC-W01 v1.4 | No supplied file appeared in the workspace. Searches of nearby filenames and Markdown/text and public discovery returned no exact copy. Reference, architecture and implementation claims remain unassessed pending source custody. |
| OII | The public portfolio and standing authorization govern the charters, evidence status and release scope. The public checkout was at revision 8ddd17296db8a4faef4ffdf984efe5851ec5be74. |
| Hydra | The public SRS charter treats telemetry as advisory. The local Cycle 005 controls demonstrate synthetic advisory and authority behavior, including false positives under shift. The local Runtime package reports an optional offline ranker. No live relationship-discovery interface was verified. |
| Reality OS | The local revision 18fdd16fe3935b37b30b58b746b53b2bf865d176 includes Observatory and Research Room modules. This checkpoint builds a standalone loopback projection and uses the existing queue link. Native room integration remains open. |
| Runtime | Local OII-RUNTIME-001-S06 v0.1.0 documents an operator approval CLI, ARC, offline ranking and canonical evidence. Reuse the approval and evidence boundary for a future adapter. Runtime execution and model routing were outside this checkpoint. |
| OCC | Reused the v1 worker-manifest contract and local isolated ingest implementation. Worker reports have a separate review lifecycle. |
| Persistent memory | The Cycle 005 authority-reservation control preserves synthetic authority context under a fixed cap. Runtime evidence persists across stages. No shared, consent-aware research event store was verified in the audited subset. The prototype fills that gap for local callers. |

[Standing authorization](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/blob/8ddd17296db8a4faef4ffdf984efe5851ec5be74/governance/standing-research-authorization-2026-11-27.md) · [Hydra SRS charter](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/tree/8ddd17296db8a4faef4ffdf984efe5851ec5be74/research/HYDRA-SRS-001)

## Evidence and limitations

SQLite transactions append canonical records in sequence. Each HMAC binds the sequence, preceding HMAC and canonical event. Retain the verified head independently to detect rollback. A trusted caller supplies the authenticated contributor and role. Host permissions protect the database, and private pages are restricted to their author. Shared records require a sharing marker and cannot depend on private events. Consent and licensing metadata are assertions in this prototype. Identity federation, external checkpoint custody, revocation and a production consent workflow remain open. The demo uses a public synthetic fixture key. Source bytes are checked at append and must be retained by the calling workflow. Integrity verifies byte identity and sequence. It cannot establish that a source supports a claim or that an attesting human is truthful. Advisory associations retain their uncertainty and epistemic class.

Five tests covered interrupted transactions, restart and checkpoint verification, conflicting retries, historical reads, record corruption and truncation, private records and consent, fabricated source digests and misleading AI associations. The browser smoke test verified initial cluster rendering and the separate advisory activity display. Only synthetic packets were handed to OCC.

| Records | Incremental SQLite ingest | Full integrity scan | Read and serialize final 200 |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.054 s | 0.018 s | 2.30 ms |
| 10,000 | 0.489 s | 0.201 s | 2.15 ms |
| 100,000 | 5.086 s | 2.084 s | 1.73 ms |
| 1,000,000 | 52.697 s | 21.244 s | 1.74 ms |

These are single-run storage and projection measurements on Windows 11 with CPython 3.15.2. Browser timing covers only the five-record fixture. Large-layout render latency and memory remain unmeasured. The scale script builds its fixtures in a temporary store.

The discovery harness used 256 held-out synthetic tasks, eight oracle calls per task per arm, condition-free scoring, and deterministic same-process replay. The five arms used hand-coded proxies. In declared order they recorded 11, 12, 8, 17 and 126 successful novel task matches out of 2,048 calls each. The plain hybrid produced 40 within-task duplicates. The two history arms filtered a frozen development corpus. The relationship ranker exploits arithmetic structure deliberately supplied by the fixture, and its proposal costs differ from other arms. Matching oracle calls controls evaluation effort alone. CPU measurements cover scoring only and often fall below clock resolution. Novelty is relative to the frozen synthetic history. A live five-arm study requires authorized participants, human time accounting, frozen tasks and actual model and Hydra bindings with matched end-to-end compute caps. The fixture results establish harness behavior and make no comparative scientific performance claim.

## Qualification status

Open gates include the Mindcorpus audit, broader repository attestation, the live human and machine comparison, native Reality OS and live Hydra integration, large browser render measurements, production identity and key custody, and independent reproduction. Reproduction request: run from a fresh checkout, verify the packet hashes, provide environment and test output, compare the discovery fingerprint, and report any disagreements in the relevant charter issue. Treat timing as host-specific. The OCC records describe partial worker results and require separate operator review.
