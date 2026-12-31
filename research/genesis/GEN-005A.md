# GEN-005A — Fixed-weight neural-style cellular update
Untrained single-channel control, not a trained neural cellular automaton. Periodic n*n grid, centered unit seed, 32 synchronous steps. Update tanh(0.5*center+0.125*(left+right+up+down)). Float64 JS. Count cells >1e-6 and sum final state. No learned morphology, no independent replication, no RAM or energy qualification.
[
  {
    "n": 16,
    "steps": 32,
    "activeAbove1e_6": 256,
    "mass": 0.9353028578278729
  },
  {
    "n": 32,
    "steps": 32,
    "activeAbove1e_6": 489,
    "mass": 0.9353029083690155
  },
  {
    "n": 64,
    "steps": 32,
    "activeAbove1e_6": 489,
    "mass": 0.9353029083690154
  }
]
