# Batch 014 — Research prioritization and instrument miscalibration
Actual container Python run: 18,000 episodes, 1,080,000 observations, CPU 2.928812627 s. Range assertions passed. 20 independent fair binary hypotheses; 60 observations; assumed reliability .8; actual .8,.65,.5. Seeds 0..1999 per configuration. Nominal acceptance abs(log odds)>=log(19). Round robin continues sampling even after threshold; other policies exclude accepted questions. Results in order round robin, finish first, uncertainty first: actual .8 resolved [10.473,12.184,2.138], wrong [.1515,.1865,.0325], coverage [20,12.9515,20]; actual .65 resolved [6.426,8.1395,.1415], wrong [.857,1.084,.016]; actual .5 resolved [4.9625,6.5305,.032], wrong [2.4435,3.22,.014]. Sparse acceptance makes uncertainty-first error estimate unstable. No actual AI agents, independent observations, equal question values; no explicit diminishing-return utility model. No target RAM qualification. Independent reproduction pending. Earlier execution records require reconciliation.
## Reproduction
```python
import random, math
def run(seed,policy,accuracy):
 r=random.Random(seed); truth=[r.randrange(2) for _ in range(20)]; odds=[0]*20; counts=[0]*20
 for t in range(60):
  eligible=[i for i in range(20) if abs(odds[i])<math.log(19)]
  if policy==0: i=t%20
  elif policy==1:
   if not eligible: break
   i=eligible[0]
  else:
   if not eligible: break
   i=min(eligible,key=lambda i:(abs(odds[i]),counts[i],i))
  obs=truth[i] if r.random()<accuracy else 1-truth[i]
  odds[i]+=(2*obs-1)*math.log(4); counts[i]+=1
 resolved=[i for i in range(20) if abs(odds[i])>=math.log(19)]
 return len(resolved),sum((odds[i]>0)!=bool(truth[i]) for i in resolved),sum(counts),sum(c>0 for c in counts)
for a in [.8,.65,.5]:
 for p in range(3):
  rows=[run(s,p,a) for s in range(2000)]
  print(a,p,[sum(x[j] for x in rows)/2000 for j in range(4)])
```
