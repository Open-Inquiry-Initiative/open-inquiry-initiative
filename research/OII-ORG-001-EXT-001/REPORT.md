# OII-ORG-001-EXT-001 — 3D-MIND research report

**Disposition** · One bounded computational pass. Biological reproduction blocked. Independent qualification pending for all gates. Intake dated 2026-11-30 local time and created 2026-12-01 04:27:05 UTC. Issue body and all comments checked (zero comments). [Canonical issue #23](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/issues/23)

| Gate | Execution disposition |
| --- | --- |
| G00 | Partial. Reconciled pinned charters; checked DOI, dates and claim lineage. Full methods and reuse rights remain unresolved. |
| G01 | Partial. Located supplements and inspected archive directories within the byte budget. No full trial corpus acquired. |
| G02 | Blocked. No verified trial-level response/label mapping with acquisition groups. |
| G03 | Executed locally. Five fixed seeds, two tasks and three feature modes with train-only label permutations. |
| G04 | Drafted an offline Hydra adapter contract. Runtime conformance pending. |
| G05 | Compared evidence boundaries and recorded local synthetic accuracy and repeatability. Biological latency, energy and cross-device generalization unqualified. |
| G06 | Documented governance and institutional prerequisites. |
| G07 | Reproducibility packet and morning handoff prepared. Independent rerun pending. |

## G00–G02 · Biological evidence and reproduction

Mritunjay, Sturm and Fu report a flexible, embedded multilayer sensor/actuator array interfaced with a 3D neural culture. The author conference abstract identifies the preparation as rat embryonic hippocampal neurons. The paper reports action-potential recordings across depths over six months and reports changes in inferred functional connectivity under chronic stimulation. Functional connectivity estimates do not establish individual synaptic mechanisms. The computational design layers a digital readout over stimulus-evoked activity from a living network. Spatially distributed access provides a way to compare readout from planar and volumetric observations. The Figure 4 caption identifies representative confusion matrices and training-dependent accuracy for 2D and 3D sensor subsets. The institutional release describes spatial and temporal discrimination. Exact held-out protocol, uncertainty at the independent-culture level, and performance values remain pending. [Version of record](https://doi.org/10.1038/s41928-026-01608-1) · [Publisher preview](https://www.researchgate.net/publication/404119864_A_three-dimensional_micro-instrumented_neural_network_device) · [Author conference abstract](https://www.mrs.org/meetings-events/annual-meetings/archive/meeting/presentations/view/2025-mrs-fall-meeting/2025-mrs-fall-meeting-4409529)

Crossref and Princeton independently confirm the April 23 publication metadata. Princeton's April 27 release and ScienceDaily's November 30 coverage share institutional provenance. The latter supplies no independent experimental evidence. The Brainoware paper describes related reservoir computation with a different preparation and tasks. Its data cannot substitute for 3D-MIND outcomes. The available sources do not independently replicate 3D-MIND. [Crossref](https://api.crossref.org/works/10.1038/s41928-026-01608-1) · [Princeton Engineering](https://engineering.princeton.edu/news/2026/04/27/new-3d-device-harnesses-living-brain-cells-computing) · [ScienceDaily](https://www.sciencedaily.com/releases/2026/11/261128193125.htm) · [Brainoware](https://doi.org/10.1038/s41928-023-01069-w)

Publisher archive listings and access attempts are recorded in [SOURCES.md](SOURCES.md). Figure 4's source archive contains a single workbook. Its size exceeded the full archive download cap for this pass. Directory names alone cannot establish that the workbook contains usable trial-level evidence. No classifier was fitted to biological observations and no reported chart was treated as a test set. To unlock G02, obtain rights-cleared response features or raw traces with class labels, culture/device/session IDs, replicate structure, and a protocol identifying the feature/readout boundaries. Split by culture/device where sample size permits. If only one culture is available, report a chronological session holdout and limit inference to that culture. Fit preprocessing on training groups only, keep repeat recordings together, mask stimulus artifacts using a frozen rule, and test input-only, no-response and group-preserving label permutations. Report class counts, confusion matrices, grouped uncertainty and failed sessions.

## G03–G05 · Synthetic baseline and comparison

The baseline is a 16-state integer recurrent ring with fixed random input weights, a leaky update, clipping and a trained nearest-centroid readout. Each example resets reservoir state. The two-channel tasks encode a pulse location or the order of two equal pulses, with timing jitter and additive noise. The final input is zero. Each of five seeds generates 240 balanced training and 120 balanced test trials from separate deterministic streams. Tests checked for duplicate inputs across each split. The same examples and readout are used for each feature mode. Nineteen permutations per seed and mode shuffle training labels while holding test labels fixed.

| Held-out accuracy across five seeds | Recurrent | No recurrence | Channel sums |
| --- | ---: | ---: | ---: |
| Spatial | 100% | 50% | 100% |
| Temporal | 92.5–99.2% | 50% | 46.7–67.5% |

Spatial channel sums matched the reservoir. This is a negative result for incremental spatial benefit. The no-recurrence readout sees the silent terminal step by design and ties at chance. It tests whether this terminal readout needs memory. The channel-sum comparison discards order by design. A direct order decoder could exploit the synthetic task signal. The experiment does not establish superiority over order-aware digital baselines. Recurrent shuffled-label medians were 3/120 spatial and 43/120 temporal across the 95 permutations per task. Especially for the highly separable spatial task, shuffling can reverse the two fitted centroids and give very low accuracy or preserve the orientation and give very high accuracy. Inspect the full null counts in [results.json](results.json). These permutations are descriptive controls, with no significance claim.

CPython 3.15.2 on Windows 11 AMD64 reproduced identical result objects in the same process. Five local whole-suite timings were 624–629 ms, covering generation, feature maps, training, evaluation and permutations. These timings do not measure dispatch or per-request latency. The biological and synthetic tasks differ. No matched accuracy comparison, cross-device biological repeatability, end-to-end latency or joule measurement is available. A fair future benchmark should use the same task, quality threshold and workload, time from request arrival to verified result, record cold and warm p50/p95 including queueing, rejected attempts and recovery, and meter wall-plug joules per verified completion. Account separately for standby, environmental maintenance, acquisition electronics, host encoding/readout, storage and dispatch, calibration, and amortized preparation under stated duty cycles. Device lifetime is distinct from stable task performance. Energy superiority remains unknown.

## G04 · Portfolio alignment

| Pinned portfolio source | Consequence for this extension |
| --- | --- |
| [OII-ORG-001](../OII-ORG-001/CHARTER.md) | Extend ORG-002 analysis and ORG-003 simulation within non-interventional scope. Parent gates retain their own numbering and qualification. |
| [OII-NCA-001](../OII-NCA-001/CHARTER.md) | Match workloads and verification boundaries before comparing substrates. |
| [OII-ABI-001](../OII-ABI-001/CHARTER.md) | Keep measured, inferred, synthetic and unknown states explicit. Keep biological outputs outside motor control. |
| [OII-KSI-001](../OII-KSI-001/CHARTER.md) | Preserve the intended classification task, source rights, failure evidence and independent review. |
| [OII-GOV-COG-001](../OII-GOV-COG-001/DECLARATION.md) | Preserve epistemic integrity and accountable oversight across substrates. |
| [HYDRA-RIE-001](../HYDRA-RIE-001.md) and [HYDRA-WSP-001](../HYDRA-WSP-001/CHARTER.md) | Use bounded routing, a deterministic fallback and a verifier distinct from the worker. Keep candidate acceptance under independent review. |
| [R-OS-OCC-001](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/blob/45a3ba2828ed16eb08340ff6fe79cebadc6572ab/research/R-OS-OCC-001/README.md) | Use immutable artifacts, explicit provenance and a pending human review disposition. |

Portfolio base commit is c9be3738117e3e903e09405a307fb896059cfc24. The adapter design maps to the task, grant and receipt pattern seen in the local worker checkpoint. Qualification of a specific capability remains separate from routing and worker availability. See [ADAPTER.md](ADAPTER.md).

## G06 · Oversight

Any future living-substrate project requires separate institutional authorization. A prospective institutional collaborator should own protocol review, animal-use and biosafety determinations, tissue provenance and handling, and stop authority. Work involving human-derived material would additionally require the institution's applicable consent, ethics and data-governance determinations. Before data exchange, confirm permissible use, retention, transfer and redistribution in writing. Review unexpected sustained activity or material changes in the proposed scope with institutional oversight before proceeding. Pattern discrimination supplies evidence about a bounded task. Cognition, subjective experience and general intelligence remain outside this evidence.

## G07 · Reproducibility

Use CPython 3.15.2 with its standard library. Run from this directory with `python -B -m unittest -v` and `python -B baseline.py`. Compare the parsed JSON with results.json. Verify SHA256SUMS.txt against the exact tracked bytes. The local work uses an isolated branch. Run `python -B stage_occ.py <new-directory>` to materialize the OCC packet. See [HANDOFF.md](HANDOFF.md) for the morning review record and OCC packet.
