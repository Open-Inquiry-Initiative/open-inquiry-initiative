import numpy as np,json,time
from pathlib import Path
# Frozen comparison: 8 fresh seeds, 24 families each, 128 cases, 8 observations.
# Paired family bootstrap; promotion requires lower utility CI >= .01,
# upper wrong-acceptance difference CI <= 0, CPU ratio <= 1.25,
# and positive utility in every seed. No tuning or candidate selection.
N=128; B=8; sigma=.15; grid=np.linspace(0,np.pi/2,64)
policies=[(1,0,1),(.5,.5,.5)]; pairs=np.array([(i,j) for i in range(4) for j in range(i+1,4)])
rows=[]
for seed in range(12012,12020):
 rng=np.random.default_rng(seed)
 for f in range(24):
  p=1+rng.normal(0,.18,(4,5))@np.stack([np.ones(64),np.cos(2*grid),np.sin(2*grid),np.cos(4*grid),np.sin(4*grid)])
  truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,sigma,(N,B)); diff=(p[pairs[:,0]]-p[pairs[:,1]])**2; row=[]
  for a,b,c in policies:
   t=time.process_time(); log=np.zeros((N,4))
   for j in range(B):
    w=np.exp(a*(log-log.max(1,keepdims=True))); w/=w.sum(1,keepdims=True)
    v=w@(p*p)-(w@p)**2; pw=w[:,pairs[:,0]]*w[:,pairs[:,1]]; z=pw@np.minimum(diff,c*sigma**2); z/=np.maximum(pw.sum(1,keepdims=True),1e-15)
    score=(1-b)*v/np.maximum(v.max(1,keepdims=True),1e-15)+b*z/np.maximum(z.max(1,keepdims=True),1e-15)
    q=p[:,score.argmax(1)].T; y=q[np.arange(N),truth]+noise[:,j]; log-=.5*((q-y[:,None])/sigma)**2
   w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); ok=w.argmax(1)==truth; acc=w.max(1)>=.95
   row.append([int(ok.sum()),int(acc.sum()),int((acc&~ok).sum()),time.process_time()-t])
  rows.append(row)
r=np.array(rows); d=r[:,1]-r[:,0]; u=(d[:,1]-5*d[:,2])/N; risk=d[:,2]/N
idx=np.random.default_rng(12120).integers(0,len(r),(10000,len(r)))
ci=lambda x:np.quantile(x[idx].mean(1),[.025,.975]).tolist()
ratio=r[:,1,3].sum()/r[:,0,3].sum(); seed_u=u.reshape(8,24).mean(1)
out=dict(policies=policies,seeds=list(range(12012,12020)),totals=r.sum(0).tolist(),utility_delta=float(u.mean()),utility_ci=ci(u),risk_delta=float(risk.mean()),risk_ci=ci(risk),cpu_ratio=ratio,seed_utility=seed_u.tolist(),promote=bool(ci(u)[0]>=.01 and ci(risk)[1]<=0 and ratio<=1.25 and min(seed_u)>0),rows=rows)
Path(__file__).with_name('rsi_geo012_results.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))