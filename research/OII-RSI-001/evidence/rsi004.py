import random, statistics, json
from collections import defaultdict
out=defaultdict(list)
for seed in range(32):
 for p in [0,.2,.6]:
  r=random.Random(seed); truth={}; tasks=[]
  for i in range(600):
   k=r.randrange(20 if i<400 else 40)
   if k not in truth or r.random()<p: truth[k]=r.randrange(64)
   tasks.append((i%4,k,truth[k]))
  for mode in ['fixed','local_verified','shared_unverified','shared_verified','shared_verified_novel']:
   caches=[{} for _ in range(4)]; shared={}; cost=correct=novelcost=noveln=0
   for i,(w,k,t) in enumerate(tasks):
    cache=caches[w] if mode=='local_verified' else shared
    pred=cache.get(k) if mode!='fixed' else None
    if mode=='shared_verified_novel' and i==400: shared.clear(); pred=None
    if pred is not None and mode=='shared_unverified': n=1; ok=pred==t
    else:
     order=([pred] if pred is not None else [])+[x for x in range(64) if x!=pred]
     n=order.index(t)+1; ok=True; cache[k]=t
    cost+=n; correct+=ok
    if k>=20: novelcost+=n; noveln+=1
   out[(p,mode)].append((cost/600,correct/600,novelcost/max(1,noveln)))
results={str(k):[round(statistics.mean(x[i] for x in v),5) for i in range(3)] for k,v in out.items()}
print(json.dumps(results,indent=2))
