# GENESIS Cycle 004
Hosted Python execution, not tower. GEN-007: sampled cgroup headroom minimum 86.4029%; peak RSS 97172 KiB; generator/restorer source 257 bytes including struct import; whole benchmark 1601 bytes. CPU generation ns for widths 32,64,128,256,512: 128832,452814,1845907,7440312,28812875. No energy or interpreter accounting.
GEN-008: analytical 3 billion bases at 2 bits/base = 750 MB haploid, 1.5 GB diploid; ASCII 3/6 GB. No biological dataset.
GEN-009: LCG seed 42, square widths above, 16 edits at evenly spaced indices, increment byte modulo 256. Patch records big-endian uint32 index and uint8 value. Descriptor conceptual uint32 seed + uint16 width, not serialized in test. 86 bytes conditional total; all five exact restoration checks passed. Raw sizes 1024,4096,16384,65536,262144; zlib sizes 1035,4107,16395,65562,262230.
GEN-010: Python list and bitset Rule 30 cross-check, periodic boundary centered seed. Widths 32,64,128,256: ones 411,1573,6273,24743; MSB-first packed zlib level 9 sizes 139,463,1594,5773; all exact. Same operator, not independent replication. Earlier DEFLATE numbers now actually reproduced.
Reproduction:
```python
import struct
def generate(n,seed):
 s=seed; a=bytearray()
 for _ in range(n*n):
  s=(1664525*s+1013904223)&0xffffffff; a.append(s>>24)
 return a
def restore(n,seed,patch):
 a=generate(n,seed)
 for i,v in struct.iter_unpack('>IB',patch): a[i]=v
 return a
for n in (32,64,128,256,512):
 a=generate(n,42)
 patch=b''.join(struct.pack('>IB',i,(a[i]+1)%256) for i in range(0,n*n,n*n//16))
 b=a[:]
 for i,v in struct.iter_unpack('>IB',patch): b[i]=v
 assert b==restore(n,42,patch)
```
Production integration, independent replication, private sync and full runtime accounting pending.