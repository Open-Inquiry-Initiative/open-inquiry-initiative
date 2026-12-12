# CORE-002 — Authorization continuity
2026-12-12. Local Python/SQLite reference experiment: 8/8 unittest cases passed in 0.244 s; 100 grant/revoke cycles, 4950 historical snapshot comparisons. PASS WITH LIMITATIONS, no canonical gate closure.

Authority stores identity, integer epoch and allowed flag in SQLite. Every grant/revoke increments epoch atomically. Permit parses snapshot identity and epoch and accepts only exact match with current allowed row. Malformed input, missing identity and database errors deny. Tests: current, cycles, malformed, regrant, reopen, revoke, unavailable, unknown. All passed.

Source SHA256 e42aec4f1d3a32c685c6fc13e8fd0f441f9facb3e61715b8dd70607ebfbc29de; raw results SHA256 a28424a196c95be95b0f38f84297dfd3ba4b5f2d6527f43679c5c8304488d705. Source and raw output delivered separately in chat; this repository record alone is not a complete reproduction bundle.

Limitations: unsigned snapshots can be forged with current epoch; no authentication, scoped permissions, rollback-resistant authority storage, concurrency/TOCTOU protection or actual process restart. Reopening SQLite is not process-restart qualification. No SDK integration or independent reproduction. Next: authenticated scoped capabilities, trusted authority rollback controls, atomic authorization/action boundary, subprocess restart tests. No production readiness claim.
