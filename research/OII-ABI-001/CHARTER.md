# OII-ABI-001 — Anatomical Body Intelligence and Synthetic Proprioception
Authorized 2026-11-28. Status: approved for execution; no gates qualified by this charter.

## Objective
Investigate a shared articulated body representation connecting simulated humanoid mechanics, sensory feedback and computational motor planning. Functional body-state estimation is not evidence of consciousness.

## Portfolio integration
Define versioned interfaces for synthetic brain and nervous-system research, humanoid robotics, adaptive biomechanical assistance, Two-Way Mirror (observed versus inferred state), Persistent World State, Hydra verification, Reality OS Observatory and Operational Command Center evidence ingestion. Integration is an engineering objective, not an assertion of deployed interoperability.

## Gates
All gates authorized; initial status pending.
- G00: Audit prior art, source availability and licenses: https://masterofvfx2070.github.io/xray-mirror/ (candidate reference, unverified), BodyParts3D, OpenSim, MuJoCo and robotic body-schema literature. Record versions, rights and limitations.
- G01: Benchmark skeletal tracking against labeled or synthetic ground truth; quantify occlusion, latency and error.
- G02: Build articulated digital twin with explicit units, coordinate frames, joint constraints and provenance.
- G03: Simulate joint mechanics and loads; compare analytical and numerical baselines.
- G04: Estimate body state from simulated encoders and inertial sensors; test noise, dropout and drift.
- G05: Retarget human motion to simulated humanoid under joint, collision and stability constraints.
- G06: Implement simulated sensory and reflex interfaces with bounded commands and fail-safe behavior.
- G07: Integrate simulated motor planning with body-state feedback; compare open-loop and closed-loop performance.
- G08: Hydra verification: inject faults, test rejection, recovery and independent checks; retain failures.
- G09: Reality OS inspection: distinguish measured, simulated, inferred and unknown state; expose uncertainty and OCC evidence manifests.
- G10: Independent reproduction from clean checkout with pinned dependencies, seeds, hashes and documented limitations.

## Execution and qualification
Start with synthetic data and isolated simulation. Freeze intended problem, baselines, metrics and acceptance thresholds before evaluation. Measure tracking error, joint-limit violations, latency, stability, recovery and resource use. Record negative results and classify each gate as pass, pass with limitations, fail, blocked or pending. Worker reports are not independent qualification. Use versioned manifests and preserve original evidence. No medical diagnosis or claim of person-specific internal anatomy from webcam footage. No human experimentation, living neural tissue or physical actuation under this initial scope; separate safety, ethical and engineering review required. Camera use must be consent-based and local by default; no personal imagery in public evidence. Audit third-party asset and code licenses before redistribution. Publish cleared reproducible artifacts under existing OII governance. Do not treat authorization as execution.

## Next handoff
Inventory existing repositories and interfaces; complete G00; build a minimal simulated articulated limb and compare known joint state against estimated state before expanding to full-body integration. Record blockers and independent verification requirements in the OCC queue.
