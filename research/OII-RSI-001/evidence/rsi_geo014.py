import numpy as np,json,time
from pathlib import Path
from scipy.stats import chi2
# Reuse frozen GEO-013 model definitions, not its execution.
exec(Path(__file__).with_name('rsi_geo013.py').read_text().split('rows=[]')[0])
# Fixed theoretical threshold: accept only if selected model residual <= chi-square 99th percentile.
# Known noise, fixed supplied curves, eight predictable queries. No fitted parameters.
threshold=float(chi2.ppf(.99,B)); rows=[]
for seed in range(14014,14022):
 rng=np.random.default_rng(seed)
 for domain,base in models.items():
  for f in range(8):
   p=base*rng.uniform(.8,1.2,(4,1))+rng.normal(0,.05,(4,1)); truth=np.arange(N)%4; noise=rng.normal(0,sigma,(N,B)); random=rng.integers(0,64,(N,B))
   for kind in ['known','far','near']:
    for adaptive in [False,True]:
     t=time.process_time(); log=np.zeros((N,4))
     for j in range(B):
      w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True)
      idx=(w@(p*p)-(w@p)**2).argmax(1) if adaptive else random[:,j]
      q=p[:,idx].T; y=q[np.arange(N),truth]+noise[:,j]
      if kind=='far': y=2+np.sin(13*x[idx])+noise[:,j]
      if kind=='near': y+=.05*np.sin(13*x[idx])
      log-=.5*((q-y[:,None])/sigma)**2
     w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); pred=w.argmax(1); acc=w.max(1)>=.95; ok=(pred==truth)&(kind=='known'); elapsed=time.process_time()-t
     t=time.process_time(); verified=acc&(-2*log[np.arange(N),pred]<=threshold); overhead=time.process_time()-t
     rows.append([seed,domain,kind,adaptive,int(ok.sum()),int(acc.sum()),int((acc&~ok).sum()),int(verified.sum()),int((verified&~ok).sum()),elapsed,overhead])
out=dict(threshold=threshold,rows=rows,columns=['seed','domain','kind','adaptive','correct','accepted','wrong_accepted','verified','verified_wrong','cpu','gate_cpu']); Path(__file__).with_name('rsi_geo014_results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
for k in ['known','far','near']:
 for a in [False,True]:
  r=np.array([r[4:] for r in rows if r[2]==k and r[3]==a]); print(k,a,len(r)*N,r.sum(0))