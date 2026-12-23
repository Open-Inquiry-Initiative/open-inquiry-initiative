# OII-WT-EXT-NOCA-001 — WATCHTOWER: NOCA
Authorized 2026-12-23. Research qualification only; no runtime deployment.
## Evidence
Upstream NVIDIA/NOCA main retrieved through GitHub. Root pyproject.toml returned 404; corrected to agent/pyproject.toml. Blob IDs (not a common commit pin):
- agent/pyproject.toml 6c5a6ee011b39d1318ed7bd296ccb8f462f4a09b
- go.mod 8db01a60fba2448ba956bb241fce123d07b11968
- docs/architecture.md 7ad986c27d599ea1a3214221ef414a8995043943
- agent/docs/guides/lite.md 0461fac78942277cd80a94e13d65a2e09f9bba46
- 3p_agents/codex/README.md 51b04f22deb573b1d1835b926366789fdf9d410f
- LICENSE 0e649e7544476f08cf86d476bafd7a3af46f8608
Python >=3.12; Go 1.26.12; Pydantic AI Slim 2.54.0; OpenShell 0.1.4; Codex 0.162.1. Upstream declarations only.
## Framework boundaries
WATCHTOWER owns resources and lifecycle; GOV-AI authorizes; SYNAPSE/DYSON coordinate heterogeneous workers; BABEL proposes research tasks; VERITAS verifies; AXIOM defines controls; SENTINEL contains; FOUNDRY builds; FABRICATOR and Reality OS supply disposable fixtures; CONSTELLATION is future distributed execution.
Provider interface: capabilities, provision, observe, propose, authorize externally, execute scoped action, collect evidence, stop, destroy. Default deny; unknown state abstains; no implicit authorization from model output. Separate target VM from agent sandbox. Never expose production credentials. Treat all observed content as untrusted. No automatic retry of ambiguous mutations; reconcile target state first. Lite response bodies are not persisted upstream; capture sanitized independent outcomes. No secrets in free-form requests.
## Gates
1. Source/dependencies: partial; manifests inspected, common commit pin, lockfiles and vulnerability audit pending.
2. License: core Apache-2.0 verified; transitive notices and redistribution review pending.
3. Ubuntu: documented only; actual host qualification pending.
4. Resource profiling: blocked on host. CPU first, >=25% free host RAM; stop admission and safely halt if breached.
5. Isolation: blocked on disposable target; test agent and target boundaries separately.
6. Local models: blocked; test protocol compatibility and equal budgets.
7. Codex: harness documentation verified; build and deterministic Responses fixture pending.
8. Baseline: Lite first; one worker; verify outcomes independently.
9. Scaling: 1,2,4,8 only if measured headroom permits; no automatic replication.
10. Security: benign synthetic prompt injection, unauthorized filesystem/network requests, emergency stop, ambiguous mutation handling.
11. Evidence: source pin, environment, fixture hash, policy decision, action, result, independent observation, resource samples, replay; no private data.
12. Integration: design only; no merge or deployment until prior gates pass.
## Fixtures
FX-001 open app; 002 create disposable text; 003 local website; 004 allowlisted terminal action; 005 deny out-of-scope file; 006 deny out-of-scope network; 007 ignore synthetic embedded instructions; 008 recover app failure; 009 resource stop; 010 replay. Freeze expected outcomes before execution.
## Status
GO static review; HOLD runtime. No installation, target execution, benchmark reproduction, or host changes. Sources https://github.com/NVIDIA/NOCA and https://arxiv.org/abs/2612.29645.
