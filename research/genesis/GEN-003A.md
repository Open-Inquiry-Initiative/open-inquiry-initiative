# GEN-003A — L-system expansion
Hosted JS exploratory execution. Axiom F; production F -> F+F-F; angle 60 degrees proposed, no geometry rendered. Each symbol ASCII byte. Rule and axiom literal payload 6 bytes plus one byte depth and one byte angle = 8 bytes, excluding grammar parser and interpreter. Output string complexity only, not geometric complexity.
[
  {
    "depth": 0,
    "symbols": 1,
    "segments": 1,
    "asciiBytes": 1
  },
  {
    "depth": 2,
    "symbols": 17,
    "segments": 9,
    "asciiBytes": 17
  },
  {
    "depth": 4,
    "symbols": 161,
    "segments": 81,
    "asciiBytes": 161
  },
  {
    "depth": 6,
    "symbols": 1457,
    "segments": 729,
    "asciiBytes": 1457
  },
  {
    "depth": 8,
    "symbols": 13121,
    "segments": 6561,
    "asciiBytes": 13121
  },
  {
    "depth": 10,
    "symbols": 118097,
    "segments": 59049,
    "asciiBytes": 118097
  },
  {
    "depth": 12,
    "symbols": 1062881,
    "segments": 531441,
    "asciiBytes": 1062881
  }
]
Reproduce: let s="F"; repeat depth times s=s.replace(/F/g,"F+F-F"); count F symbols. No measured RAM reserve or energy. Depth capped at 12. No independent replication.
