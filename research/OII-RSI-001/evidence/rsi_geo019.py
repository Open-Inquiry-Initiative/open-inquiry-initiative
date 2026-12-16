import numpy as np,json
rng=np.random.default_rng(19019)
# Fixed dictionary, separate fit, selection and final observations.
rows=[]
for seed in range(8):
 r=np.random.default_rng(19019+seed)
 for kind in ['linear','quadratic','cubic','sine','outside']:
  counts=dict(baseline_accept=0,expanded_accept=0,correct_family=0,wrong_accept=0)
  for i in range(256):
   x=r.uniform(-1,1,192); a=r.uniform(.7,1.3); noise=r.normal(0,.1,192)
   basis=np.column_stack([np.ones(192),x,x*x,x**3,np.sin(3*x)])
   y=.2+.3*x+a*({'linear':x,'quadratic':x*x,'cubic':x**3,'sine':np.sin(3*x),'outside':np.cos(9*x)}[kind])+noise
   models=[[0,1],[0,1,2],[0,1,3],[0,1,4]]; names=['linear','quadratic','cubic','sine']; pred=[]
   for m in models:
    b=np.linalg.lstsq(basis[:64,m],y[:64],rcond=None)[0];pred.append(basis[:,m]@b)
   mse=np.array([np.mean((p[64:128]-y[64:128])**2) for p in pred]); winner=int(np.argmin(mse+.002*np.array([0,1,1,1])))
   # fixed absolute final MSE gate, no test tuning
   base=np.mean((pred[0][128:]-y[128:])**2)<=.016
   if base:winner=0
   accept=np.mean((pred[winner][128:]-y[128:])**2)<=.016
   counts['baseline_accept']+=int(base);counts['expanded_accept']+=int(accept);counts['correct_family']+=int(accept and names[winner]==kind);counts['wrong_accept']+=int(accept and names[winner]!=kind)
  rows.append(dict(seed=seed,kind=kind,**counts))
out={'rows':rows,'cases_per_row':256,'noise_sd':.1,'gate_mse':.016,'selection_penalty':.002}
open('/mnt/data/rsi_geo019_results.json','w').write(json.dumps(out,indent=2)+'\n')
for k in ['linear','quadratic','cubic','sine','outside']:
 print(k,{c:sum(z[c] for z in rows if z['kind']==k) for c in counts})