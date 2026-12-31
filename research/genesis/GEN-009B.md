# GEN-009B — Modification saturation
Executed Python hosted container, 256x256 LCG seed 42, random.Random(42) sampled sorted unique indices, each byte incremented by random integer 1..255 modulo 256. Patch >IB records; conceptual 6-byte descriptor. zlib level 9. All ten exact restoration checks passed.
density,edits,raw,patch,compressed_patch,compressed_full
0,0,65536,6,14,65562
.001,66,65536,336,297,65562
.01,655,65536,3281,2443,65562
.05,3277,65536,16391,12286,65562
.1,6554,65536,32776,24602,65562
.2,13107,65536,65541,48365,65562
.25,16384,65536,81926,60157,65562
.5,32768,65536,163846,116462,65562
.75,49152,65536,245766,170768,65562
1,65536,65536,327686,223726,65562
Raw patch crossover approximately 20%; compressed crossover bracket 25–50%. Decoder, metadata, energy and RAM reserve not accounted for. Single seed and synthetic uniform edits; not production integration. Reproduce with Python random, struct and zlib as described.