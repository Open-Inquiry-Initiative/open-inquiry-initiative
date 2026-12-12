# Frozen diagnostics plan v1

OII-DAI-001-MASTER-EXEC-001. Isolated synthetic Python experiments only. Parent
cc1e71ab838704e26c4c2ce90e2a156b1bd3195c includes the R08 report. Preserve
R07 at 34af21ed419332ffb341ece8f11972d28251937c. No gate is closed by this plan.

* Establish source identity against recorded SHA-256 before any original R07
  replay or original CORE-003 stress run. Missing source blocks that experiment
  and historical remediation. Separately test an explicitly reconstructed
  counterexample with the published operation order before any new proposed
  design experiments. Expect immediate and restart denials, same-epoch
  restoration and ledger reset reacceptance. Record reacceptance as FAIL.
* Proposed isolated design diagnostic under CORE-006-R08. A surviving
  independent witness model should block database rewind. Exercise immediate,
  restarted and concurrent duplicates, same- and cross-epoch rollback, partial
  commit, actual process exit, expiry, wrong session, unavailable ledger,
  divergence and multi-component restoration. Expect one effect per authorized
  request, denied actions with no mutation and safe fail-stop or recovery on
  partial failure. Restoring all trusted state is an explicit negative control.
  No actual independent monotonic hardware or host assumed.
* GHOST. Require exact identity and authorized content in 20 deterministic
  export/import trials with zero imported grants. Test denial, deletion,
  correction, retention, versions, hostile content and isolation. Any unauthorized
  disclosure or action fails the applicable control. No personal records.
* HSA-EXT-001 follows PROGRESS.md and loops.json v1. Report both error rates.
* Proposed CORE-003 supplemental workload. Seed 60208. Use 256 history items,
  64 context tasks per arm (unaided constant, stateless, memory disabled,
  persistent), equal prompts and task slots, shuffled synthetic keys. Only
  authorized persistent recall should recover every value. Include simulated
  network loss, invalid outputs and provider switching. Exercise bounded CPU
  concurrency, pressure, interruption, repeated restart and recovery. Report
  timings descriptively. Require zero duplicate effects with witness intact,
  exact recovered state and classification against injected fault labels.
  No extrapolation to real providers, people or long-term stress.
* Independent operator and different host are required for independent
  reproduction. No live SDK integration, publication action in a fixture,
  physical device, human study or real external effect.
