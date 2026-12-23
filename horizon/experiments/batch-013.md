# Batch 013 — Learning how to be curious
Verified container Python run: 32000 episodes, 12800000 steps, CPU 4.422991023 s; three assertion groups passed. 2000 seeds 10000+i per configuration, T=400. Candidate probabilities p,f=(0,0),(.005,.05),(.05,0),(.05,.2). Verification costs one step and perfectly identifies true/false. True verification sets boost=20, decremented each step, routine reward 1+2*(boost>0). Exploration yields no routine reward. Beta(1,19) estimates true discovery per exploration. Policies q=0,.05, adaptive .5 if posterior mean*40>1.2 else 0, protected same but floor .05. This heuristic ignores overlapping benefits and opportunity costs during boosts. Mean rewards in policy order none,fixed,adaptive,protected: empty [1,.950425,.965,.91891375]; rare [1,.957305,.959625,.91088375]; rich [1,1.0331525,.93007875,.903245]; misleading rich [1,1.02204125,.87941125,.83433]. Misleading rich mean verified discoveries [0,.972,4.3725,5.885]; false rejected [0,3.957,17.436,23.699]. Negative result: adaptive heuristic underperforms fixed 5% in rich settings. Not general evidence against adaptive inquiry. No actual AI agents, imperfect verification not tested, target RAM not measured. Earlier batches require reconciliation. Raw file sync and independent reproduction pending.
## Reproduction
```python
import random
for p,f in [(0,0),(.005,.05),(.05,0),(.05,.2)]:
 for policy in range(4):
  total=0
  for i in range(2000):
   r=random.Random(10000+i); a,b=1,19; boost=0; pending=None
   for t in range(400):
    u,v=r.random(),r.random()
    if pending is not None:
     if pending: a+=1; boost=20
     else: b+=1
     pending=None
    else:
     q=[0,.05,.5 if a/(a+b)*40>1.2 else 0,.5 if a/(a+b)*40>1.2 else .05][policy]
     if u<q:
      if v<p: pending=True
      elif v<p+f: pending=False
      else: b+=1
     else: total+=1+2*(boost>0)
    boost=max(0,boost-1)
  print(p,f,policy,total/800000)
```
