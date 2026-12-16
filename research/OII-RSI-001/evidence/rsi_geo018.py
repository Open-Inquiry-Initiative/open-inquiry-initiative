import numpy as np,json
# Four outcomes under known Gaussian model; planning target is expected optimal accuracy, not guaranteed posterior.
from statistics import NormalDist
z=NormalDist().inv_cdf(.95)
rows=[]
for seed in range(18018,18026):
 r=np.random.default_rng(seed)
 for d in [0,.1,.25,.5,1,2]:
  for budget in [16,64,256]:
   n=4096; truth=r.choice([-1,1],n); ll=d*(truth*d/2+r.normal(size=n))
   accepted=np.abs(ll)>=np.log(19)
   need=np.inf if d==0 else np.ceil((2*z/d)**2)
   status=0 if d==0 else 1 if need>budget else 2
   counts=[int(accepted.sum()),int((~accepted).sum()) if status==2 else 0,int((~accepted).sum()) if status==1 else 0,int((~accepted).sum()) if status==0 else 0]
   rows.append(dict(seed=seed,d=d,budget=budget,counts=counts,wrong=int((accepted&(np.sign(ll)!=truth)).sum())))
print(json.dumps(dict(columns=['accepted','more_evidence','budget_insufficient_for_target','structural'],rows=rows),separators=(',',':')))