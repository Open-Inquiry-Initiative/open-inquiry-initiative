# GEN-001B — Cross-check and explicit baseline
Executed hosted JS, 2026-12-30. Compare Boolean Rule 30 with truth-table implementation, periodic boundaries, centered seed. RLE baseline uses one initial bit byte and uint16 run lengths; no general compression claim. Both implementations authored in same session; not independent replication. RAM/energy unavailable.

Results:
[
  {
    "n": 32,
    "match": true,
    "packedBytes": 128,
    "rleBytes": 751
  },
  {
    "n": 64,
    "match": true,
    "packedBytes": 512,
    "rleBytes": 3019
  },
  {
    "n": 128,
    "match": true,
    "packedBytes": 2048,
    "rleBytes": 12437
  },
  {
    "n": 256,
    "match": true,
    "packedBytes": 8192,
    "rleBytes": 48847
  }
]

Reproduction: initialize two identical centered single-cell arrays a,b; for n rows compare each cell and append a to flat bitstream; update a with left XOR (center OR right), b with (30 >> ((left<<2)|(center<<1)|right)) & 1. Count transitions in flat stream plus one for run count. Packed bytes=n*n/8; RLE bytes=1+2*run count. Decoder overhead excluded from all sizes. Next: general-purpose compression and full decoder accounting.
