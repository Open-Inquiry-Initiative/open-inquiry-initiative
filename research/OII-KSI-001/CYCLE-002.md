# OII-KSI-001 Cycle 002

Cycle 001's unit-interval stencil errors reproduced exactly in an independently written Python implementation. The full 1D boundary-value solve then passed grid refinement, an analytical reference, a tridiagonal versus discrete eigenmode comparison, and a residual check. On the 128-interval grid the maximum solution error was approximately 0.000050201. Observed convergence orders were 2.00209, 2.00052 and 2.00013. The raw solutions and seven control outcomes are in the OCC packet.

All four FUS unit-square single-mode and two-mode Poisson cases reproduced within an absolute error tolerance of 1e-10 against the documented reference errors. The run used NumPy 2.2.6 and SciPy 1.16.3 in an isolated Python 3.11 environment with one BLAS thread. CG converged on all grids, and all six FUS verifier controls matched their expected outcomes. Residuals vary with the numerical stack. The source examples remain synthetic Poisson cases. [FUS preliminary](../OII-FUS-001/G00-PRELIMINARY.md), [FUS continuation 002](../OII-FUS-001/CONTINUATION-002.md), [FUS continuation 003](../OII-FUS-001/CONTINUATION-003.md)

A 1% common forcing bias passed the paired solvers' agreement and a residual computed against the same biased equation. The validator pinned to the intended forcing rejected it. This control illustrates the need to bind scientific inputs independently of producer claims. Incorrect values and altered bytes failed. Missing evidence, an injected missing dependency and an injected interrupt returned BLOCKED. Process crashes, durable recovery, additional operators and external replication remain open.

## Reconciliation and integration

| Surface | Finding and disposition |
| --- | --- |
| OII public initiative | Audited the five published branch heads and focused on the KSI, FUS, governance, ACM and OCC references. The repository has no top-level license at the reviewed base. |
| Planetary Systems Integration | Main and ten public research branch heads provide prior art for staged reproduction. The archived PSI manifest, checksum inventory and licensing declaration are useful precedents. Their experiment and scoped license remain with their own package. |
| Open Problems | The public remote had no branch heads or files. |
| OII-OEI-001 | The portfolio intake records dependency discovery, adapter review and upstream provenance. The canonical specification remains unresolved in that inventory. KSI links to that discovery lane and adds experiment-level acceptance and evidence. |
| OII-FUS-001 | Its cross-solver and residual checks directly overlap KSI. Both published Poisson baselines feed the registry. A published specialized benchmark and its license and physical-validation review remain open. |
| Hydra and HYDRA-ACM-001 | Reuse the existing orchestration and context policy lanes. The proposed boundary is a trusted worker running the checker and reporting a packet with hashes. No Hydra producer or ACM policy comparison ran for KSI. |
| OII Runtime | Use its execution boundary to carry argv, exit status and hashed artifacts when a versioned consumer is wired. The verifier already exposes a CLI. A pinned Runtime end-to-end invocation remains open. |
| Reality OS Observatory and R-OS-OCC-001 | Reuse OCC v1 via its explicit repository manifest handoff. The local service verifies hashes and renders evidence and review state separately. No browser or deployed Observatory consumer was exercised for KSI. |
| OII-RAMI-001 | FUS identifies failure frequency, recovery time, repair effort and traceability. KSI measured control outcomes, elapsed fixture time and traceable artifact digests. Matched orchestration budgets, repair effort and recovery-time distributions remain open. |

Base initiative commit is `e5e3e11b7b096b61cf5fd27c230b2c9ba94af2`. The OCC implementation was read from the pinned commit `18fdd16fe3935b37b30b58b746b53b2bf865d176` and exercised in disposable storage. Existing worktrees were treated as read-only sources. Discovery covers the public organization listing, relevant pinned local references and the available portfolio inventory. Historical private refs and off-host evidence were not exhaustively inspected. The primary sources are cited by identifier. No external code or data is bundled. The replay imports NumPy and SciPy from separately installed wheels. Third-party integration requires rights review. [Initiative repository](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative), [PSI repository](https://github.com/Open-Inquiry-Initiative/planetary-systems-integration), [NASA-STD-7009B](https://standards.nasa.gov/standard/nasa/nasa-std-7009)

## Gate dispositions

| Gate | Disposition | Evidence or blocker |
| --- | --- | --- |
| G00 | PASS WITH DOCUMENTED LIMITATIONS | Public and available linked local inventory reconciled. Historical/private coverage remains incomplete. |
| G01 | PASS WITH DOCUMENTED LIMITATIONS | Versioned provenance, source roles, evidence and rights observations. The Sandia DOI was unreachable in this session and the FDA deep link redirected to its general catalog. |
| G02 | PASS WITH DOCUMENTED LIMITATIONS | Registry v1 covers one executed mathematical mechanism and a proposed cross-discipline transfer. |
| G03 | PASS | Explicit equations, domains, grids, convergence and comparison thresholds and failure hypotheses for the bounded fixture. |
| G04 | BLOCKED | Prior OII experiments reproduced. An independently sourced published numerical benchmark has yet to be selected and reproduced. |
| G05 | BLOCKED | Solver comparisons used matching inputs. A matched-budget comparison with the existing orchestration implementation remains open. |
| G06 | PASS WITH DOCUMENTED LIMITATIONS | OCC handoff exercised locally. Hydra, Runtime and application-level regression tests remain open. |
| G07 | BLOCKED | Transient thermal transfer and comparative RAMI measurements await experiments. |
| G08 | PASS WITH DOCUMENTED LIMITATIONS | OCC's existing rendered review surface consumed the packet locally. Hydra evidence adapter and Observatory visualization remain open. |
| G09 | BLOCKED | Fresh implementation and fault analysis completed. Independent party replication and broader sensitivity analysis remain open. |
| G10 | PASS WITH DOCUMENTED LIMITATIONS | Cleared source, registry, numerical outputs, limitations and OCC packet assembled for the research branch. The package is scoped to these computational experiments. |

## Reproduce

From this directory with Python 3.11 or newer, preserve archived evidence by using a separate output directory. For the FUS replay use Python 3.11 and the pinned requirements in an isolated environment.

```sh
python -B run.py replay-output
python -B registry.py registry.json
python -m pip install -r requirements-replay.txt
python -B replay_fus.py replay-output/fus-replay.json
```

The OCC v1 packet lives in `occ/`. Its worker outcome is `reported-partial`, and its hashed artifacts are under `occ/artifacts/ksi-cycle002/`. In a disposable SQLite database, pinned OCC v1 ingestion and idempotent retry each returned one packet, and the rendered queue showed the packet ID, reported outcome and verified integrity state. Numerical verification comes from the research runner. The archived results support computational evaluation under OII-EPI-001 level 03 for the tested Poisson cases. Independent-party review remains pending. The package was authored with Codex assistance.
