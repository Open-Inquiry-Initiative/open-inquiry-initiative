# Additional isolated controls

These are new tests under the frozen scope. Keep all earlier inputs and negative controls.

* For HSA-EXT-001 over a longer synthetic session, use 128 tasks with seven
  ordered receipts each. Repeat identical acknowledgment text once after
  every advancing receipt. Require zero false stalls on these 896 turns.
  Reopen from a serialized checkpoint after the third receipt of every
  task. Interrupt every eighth save before commit, keep the previous prefix,
  then recover the missing receipt from the trusted event source. Require
  exact final references on 128 tasks and 16 detected interruptions.
  Check rejection of truncated state, stale overwrite and unavailable
  authority. Trusted single writer, SQLite FULL and no randomness.
* For CORE-006 fixture review, preflight inconsistent external state before
  writing anything. Reject malformed witness values through the normal denial
  channel. Preserve observed failures of the initial implementation. Check
  stale sessions across a process boundary in addition to newly signed IDs.
* For GHOST, require no disclosure of a preference revoked during preparation
  of a response. Validate the final display inputs together. Keep the earlier
  exposure as an adverse finding and retest the sequence.
* Report queue occupancy from submission until dispatch separately from service
  time, along with success and rejection counts for structured replies. Raw
  timings and environment vary. No performance threshold or human claim.
