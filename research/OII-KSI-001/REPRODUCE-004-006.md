# Independent reproduction package

Record the checkout commit, OS, Python version, reviewer identity, date and any deviations. Use a fresh checkout of the research branch and run these commands from `research/OII-KSI-001`. The public science replay uses Python 3.11+ and the standard library.

```sh
python -B check_release.py
python -B vortex.py build review-vortex.json
```

The builder emits the result SHA-256. Substitute it for `DIGEST` in the verification command. Retain the output file, build digest, command and exit code. The verifier returns 0 for PASS, 1 for FAIL and 2 for BLOCKED.

```sh
python -B vortex.py verify review-vortex.json --digest DIGEST
```

Compare the six amplitudes against the continuum reference and refinement orders in Cycle 004. Use absolute numerical tolerances across operating systems and math libraries. Exact byte reconstruction is a same-environment checkpoint assertion. Verify the intended viscosity directly from the publication before reviewing the produced values. A skeptical reproduction can implement a periodic stencil independently and assess whether the exact modal decay and second-order error survive. Archive disagreements as well as passing results. [Cycle report and limits](CYCLES-004-006.md) · [Published benchmark, §4.2](https://web.stanford.edu/group/tfsa/TF_reports/TF-134_Schmitt.pdf)

## Authorized integration replay

Use Node 22+ and export `HYDRA-002` from commit `e72e682f209270c3ebb4503f04607e9ef8436c16`. Export the `amp` package from the OII Runtime S02 commit `f6e840e6a397d8ca4df40dbdd8bd05bd0692d200` into a separate directory. Use committed files and retain the source pins. These sources are access-controlled and excluded from this public package. Their absence blocks this lane. Use a new result directory.

```sh
python -B qualify.py review-trials AMP_EXPORT_ROOT HYDRA_EXPORT/HYDRA-002/controller.mjs
```

The harness launches local child processes, performs an explicit hard kill in each workflow, and tests recovery against an uninterrupted control. Review `trials.json` and `science.json`. Timing records are observations and should vary across environments. The recovery comparison expects identical bytes within each local control pair. An authorized OCC reviewer can ingest the `occ/` directory using the v1 intake in disposable storage and verify five records, idempotence and integrity display. Preserve the original packets. [OCC charter](https://github.com/Open-Inquiry-Initiative/open-inquiry-initiative/tree/research/r-os-occ-001/research/R-OS-OCC-001)

For a review disposition, report the commit, evidence locations and SHA-256 digests, numerical outcomes, controlled failures, resource limits, and whether the reviewer reproduced the scientific or infrastructure lane. Independent-party qualification requires the reviewer’s own execution and assessment.
