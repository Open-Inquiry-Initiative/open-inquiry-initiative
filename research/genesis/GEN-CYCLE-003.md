# GENESIS cycle 003 — bounded exploratory screens
Hosted JS execution. No RAM reserve, CPU or energy instrumentation; no tower use. No independent replication. All parameter sizes exclude decoder. Texture/terrain size assumes uint32 seed and uint16 square width, fixed algorithm. No perceptual quality claim.

GEN-002A: LCG state=(1664525*state+1013904223) mod 2^32; output high byte. Compare seeds 42/42 and 42/43 pixelwise. GEN-002B: generate 81 high bytes with seed 42, arrange 9x9; bilinear interpolate to n*n using coordinates x*8/(n-1), y*8/(n-1), round nearest; checksum sum of output bytes. GEN-004A: 64 bits initialized from high bit of LCG with listed seeds; 1024 proposals select (next state >>>16)%64; accept flip only if increases ones count. Trivial monotone fitness positive control, not open-ended evolution.

[
  {
    "test": "GEN-002A",
    "n": 32,
    "bytes": 1024,
    "parameterBytes": 6,
    "match": 1024,
    "diff": 1018,
    "mean": 129.802734375
  },
  {
    "test": "GEN-002A",
    "n": 64,
    "bytes": 4096,
    "parameterBytes": 6,
    "match": 4096,
    "diff": 4078,
    "mean": 128.80712890625
  },
  {
    "test": "GEN-002A",
    "n": 128,
    "bytes": 16384,
    "parameterBytes": 6,
    "match": 16384,
    "diff": 16309,
    "mean": 128.45904541015625
  },
  {
    "test": "GEN-002A",
    "n": 256,
    "bytes": 65536,
    "parameterBytes": 6,
    "match": 65536,
    "diff": 65279,
    "mean": 127.80812072753906
  },
  {
    "test": "GEN-002B",
    "n": 32,
    "bytes": 1024,
    "parameterBytes": 6,
    "checksum": 132344
  },
  {
    "test": "GEN-002B",
    "n": 64,
    "bytes": 4096,
    "parameterBytes": 6,
    "checksum": 530956
  },
  {
    "test": "GEN-002B",
    "n": 128,
    "bytes": 16384,
    "parameterBytes": 6,
    "checksum": 2126997
  },
  {
    "test": "GEN-004A",
    "seed": 1,
    "initial": 29,
    "final": 64,
    "accepted": 35
  },
  {
    "test": "GEN-004A",
    "seed": 2,
    "initial": 32,
    "final": 64,
    "accepted": 32
  },
  {
    "test": "GEN-004A",
    "seed": 3,
    "initial": 30,
    "final": 64,
    "accepted": 34
  },
  {
    "test": "GEN-004A",
    "seed": 4,
    "initial": 30,
    "final": 64,
    "accepted": 34
  },
  {
    "test": "GEN-004A",
    "seed": 5,
    "initial": 24,
    "final": 64,
    "accepted": 40
  }
]
