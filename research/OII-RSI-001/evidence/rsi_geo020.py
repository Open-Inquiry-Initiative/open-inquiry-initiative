import numpy as np,json,time
from scipy.stats import chi2
# Frozen protocol: 8 seeds, 128 cases/family; independent fit, selection, confirmation.
# Budget 192 cost units; sensor SD .2/.1/.05, costs 1/3/12.
# Select sensor by inverse variance/cost; 64 cost units per split.
# Acceptance: confirmation predictive residual with fitted-parameter uncertainty.
# Gates: >=90% correct known acceptance, <=5% wrong among accepted,
# >=95% rejection each unknown family. No tuning after evaluation.
t=time.process_time(); rows=[]
names=['linear','quadratic','cubic','sine','outside','near_sine']
models=[[0,1],[0,1,2],[0,1,3],[0,1,4]]
for seed in range(20020,20028):
 r=np.random.default_rng(seed)
 for kind in names:
  for policy,s in [('cheap',0),('information_cost',1)]:
   sig=[.2,.1,.05][s]; cost=[1,3,12][s]; n=64//cost
   c=dict(accepted=0,correct=0,wrong=0,ambiguous=0,fit_reject=0,spent=0)
   for i in range(128):
    x=r.uniform(-1,1,3*n); a=r.uniform(.7,1.3); B=np.column_stack([np.ones(3*n),x,x*x,x**3,np.sin(3*x)])
    y=.2+.3*x+a*dict(linear=x,quadratic=x*x,cubic=x**3,sine=np.sin(3*x),outside=np.cos(9*x),near_sine=np.sin(3*x)+.02*np.cos(9*x))[kind]+r.normal(0,sig,3*n)
    fits=[]; scores=[]
    for m in models:
     A=B[:n,m]; b=np.linalg.lstsq(A,y[:n],rcond=None)[0]; pred=B[:,m]@b; fits.append((m,A,pred)); scores.append(np.sum((pred[n:2*n]-y[n:2*n])**2)/sig**2+2*len(m))
    order=np.argsort(scores); w=order[0]; c['spent']+=2*n*cost
    if scores[order[1]]-scores[w]<2: c['ambiguous']+=1; continue
    m,A,pred=fits[w]; H=B[2*n:,m]; e=y[2*n:]-pred[2*n:]; V=np.eye(n)+H@np.linalg.pinv(A.T@A)@H.T
    q=e@np.linalg.solve(V,e)/sig**2; c['spent']+=n*cost
    if q>chi2.ppf(.99,n): c['fit_reject']+=1; continue
    c['accepted']+=1; c['correct']+=int(names[w]==kind); c['wrong']+=int(names[w]!=kind)
   rows.append(dict(seed=seed,kind=kind,policy=policy,**c))
out=dict(rows=rows,cases_per_row=128,cpu_seconds=time.process_time()-t)
open('rsi_geo020_results.json','w').write(json.dumps(out,indent=2)+'\n')
for p in ['cheap','information_cost']:
 for k in names:
  z=[a for a in rows if a['policy']==p and a['kind']==k]; print(p,k,{j:sum(a[j] for a in z) for j in c})
print(out['cpu_seconds'])