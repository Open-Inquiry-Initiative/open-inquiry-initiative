# PKA-001 technical qualification — 2026-12-13

Status: partial static inspection; no execution or revision pinning claimed.

## Observed upstream blobs
- nemocake/arena-graph package.json: 8ab835c624994281d35cd221f084dfec0eafbd7c; Three.js ^0.170.0, MediaPipe tasks-vision ^0.10.32, Vite ^6.0.0 and GLSL tooling.
- src/graph/GraphData.js: 3069e052a5557e45daba4269d5f4dc53b4e6e84d; channel/block model, adjacency, BFS, mutable input node data, ordinary object indexes. Test duplicate IDs, dangling edges, reserved property names, input mutation and large graphs. Findings are inspection hypotheses, not demonstrated vulnerabilities.
- LICENSE: f0194a759413cd28860116c321393b081d9542b1; MIT, copyright 2026 nemocake. Preserve notice if reusing code.
- nemocake/claude-obsidian-assistant README.md: 8ca82ccf255abcd5332c32c15f64a64d937fb18c; structured vault, project sync and canvas generation. LICENSE path returned 404; hold copying until rights established. Blob IDs are not repository revision pins.

## Proposed contract
Canonical versioned JSON/Markdown knowledge store; typed directed edges; stable node IDs; evidence references and verification status; separate personal/institutional access domains; renderer read-only by default. Arena adapter is a lossy view, never canonical. Preserve contradictions and unknowns; no inferred evidence from proximity. No external API tokens or private data for baseline.

## Frozen candidate test plan (not executed)
Synthetic graphs 100, 1000, 10000 nodes; deterministic generation; test unique IDs, dangling edges, directed reachability, contradictory evidence, permission filtering before rendering, export/import, renderer removal, deterministic replay. Compare CPU graph construction, peak memory and native/software rendering separately. Require zero unauthorized nodes/edges, zero silent loss in canonical round trip, exact path agreement with independent oracle. Record unsupported visual relations explicitly. Pin full upstream revisions and audit lockfiles before dependency installation. Independent verification pending.
