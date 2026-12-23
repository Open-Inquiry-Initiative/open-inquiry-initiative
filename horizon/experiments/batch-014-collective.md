# Experiment 39 — Collective inquiry
Executed deterministic Python recurrence. N=1,2,4,8,16,32,64,128; k researchers; p=.01; r=3; T=400. Initially u=1; each step reward u*(N-k)+(1-u)*N*r; u*=(1-p)**k. Normalize by N*T. With k=1 rewards [2.263462915,2.386219096,2.447597186,2.478286232,2.493630754,2.501303016,2.505139146,2.507057211]. Exhaustive k=0..N sweep actually favors k=N in every tested population; one-researcher allocation is not optimal here. Permanent shared benefit, independent attempts, perfect verification, zero coordination costs, no fixed total compute constraint. Not a replication of temporary benefits model in experiment 35. Two assertions passed. Independent reproduction pending. Earlier execution claims require audit.
```python
def reward(n,k,p=.01,r=3,T=400):
 u=1.; total=0.
 for t in range(T):
  total+=u*(n-k)+(1-u)*n*r
  u*=(1-p)**k
 return total/(n*T)
for n in [1,2,4,8,16,32,64,128]:
 k=max(range(n+1),key=lambda k:reward(n,k))
 print(n,reward(n,1),k,reward(n,k))
```
