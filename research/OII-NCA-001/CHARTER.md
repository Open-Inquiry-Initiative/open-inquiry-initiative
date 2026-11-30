# OII-NCA-001 — Native and Adaptive Computational Architectures

Authorized 2026-11-29. Status: exploratory; no gates executed or qualified by this charter.

## Objective
Evaluate independently selected arithmetic, vector and address widths. Preserve correctness and intended-problem integrity while measuring performance, area and energy. The N128 social-media proposal (user-supplied screenshots, AI-generated imagery) is inspiration, not evidence of working silicon or novelty. Audit attribution and licensing before reproducing source materials.

## Gates
- G00: Prior art and provenance audit, including existing wide arithmetic and RISC-V proposals.
- G01: Reproducible software 128-bit integer baseline with arbitrary-precision oracle.
- G02: Matched 64-bit multiword versus wide arithmetic benchmarks; control compiler, workload and correctness.
- G03: Adaptive width dispatch; measure overhead and reject unsafe narrowing.
- G04: ISA simulation; specify overflow, signedness, addressing and ABI.
- G05: Isolated RTL prototype.
- G06: Formal arithmetic and boundary verification.
- G07: FPGA synthesis and conditional physical testing.
- G08: Matched area, timing, power and energy analysis; distinguish estimates from measurements.
- G09: Hydra dispatch and Reality OS inspection integration, preserving fallback and evidence.
- G10: Independent reproduction and cleared open publication.

## Falsification and safeguards
Reject speedup claims if matched end-to-end measurements do not support them. Integer width is not floating-point precision or AI capability. Compare existing optimized implementations; record negative results, compiler versions, seeds, artifacts and limitations. Begin with CPU software; hardware procurement and fabrication require separate resource review. Apply standing OII governance and OII-KSI-001 intended-problem integrity. No claim of compatibility, silicon implementation or independent qualification until demonstrated.
