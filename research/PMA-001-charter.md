# OII-PMA-001 — Persistent Memory and Agentic Infrastructure
Authorized 2026-12-13. Status: authorized, qualification pending; no benchmark or implementation pass claimed.

## Sources
- https://github.com/zellige-ai/basinkv
- https://arxiv.org/abs/2612.17084
- https://github.com/openai/symphony
- https://github.com/openai/plugins
- https://github.com/openai/openai-agents-python
- https://github.com/openai/evals
- https://github.com/openai/codex
Additional candidates: Agents JS, Realtime Agents, Cookbook, Codex Security, Codex Plugin CC, MCP Extensions; resolve exact upstream URLs and revisions before adoption.

## Workstreams
PMA-001 source/version/license audit; PMA-002 CUDA compatibility; PMA-003 baseline KV benchmarks; PMA-004 RAM/VRAM/NVMe/PCIe profiling; PMA-005 SGF implementation audit; PMA-006 long-context recall; PMA-007 contradiction/corruption; PMA-008 GHOST memory adapter; PMA-009 HYDRA inference adapter; PMA-010 Symphony/OCC interoperability; PMA-011 OpenAI infrastructure/security; PMA-012 Reality OS telemetry observatory; PMA-013 independent reproduction/publication.

## Execution
Preserve baseline and dirty worktrees. Pin upstream revisions and licenses before importing. CPU-first; RTX 2070 SUPER compatibility probe before GPU workloads. Start with 1–3B models and 4K–128K progressive context, minimum 8 GiB and 25% free host RAM, bounded disposable storage, synthetic/public fixtures only, no paid services. Stop on resource violations. Compare full KV, quantized/offloaded baseline, BasinKV and SGF separately; combine only after compatibility demonstrated. Measure quality, throughput, latency, total resident and disk usage, retrieval failures, contradiction handling, deletion/consent, restart and rollback. Freeze acceptance criteria before runs. Report negative results and independent reproduction status. No claims of unlimited VRAM, perfect recall or additive speedups.

## Integration
GHOST human-facing continuity; JARVIS/OCC orchestration; HYDRA compute; KDF/GOV-AI authoritative evidence; Reality OS measured telemetry. External components interchangeable. No production replacement until qualification; preserve provenance and existing governance.
