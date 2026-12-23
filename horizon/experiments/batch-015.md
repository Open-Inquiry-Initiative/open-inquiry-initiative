# Batch 015 — Fixed compute collective inquiry
Executed Python in container, 30 configurations, three assertions passed. No Codex. C=16,T=400,p=.05,L=20,r=3. One research unit, 15 productive units. Equal partitions, random research assignment. Shared hit probability p, isolated p/n. Expected active benefit 1-(1-hit)**min(t,L). Overhead multiplier 1-h*(n-1)/15. n=1,2,4,8,16; h=0,.02,.1. Shared zero-overhead reward 2.1138050059355806 for all n. Isolated zero-overhead rewards 2.1138050059355806,1.6644665096508058,1.3440356675307656,1.1527819854428365,1.0483159304489542. Shared h=.1 rewards 2.1138050059355806,2.09971297256269,2.0715289058168946,2.015160772325274,1.9024245053420186. This is an expected-value toy model, not actual agents. Perfect sharing and verification, homogeneous partitions, imposed overhead, no specialization. Not full replication of experiment 35. No target RAM measurement or independent reproduction. Earlier execution claims require audit.
```python
for n in [1,2,4,8,16]:
 for shared in [False,True]:
  for h in [0,.02,.1]:
   hit=.05 if shared else .05/n
   reward=sum(15*(1+2*(1-(1-hit)**min(t,20)))*(1-h*(n-1)/15) for t in range(400))/6400
   print(n,shared,h,reward)
```
