import numpy as np,json,time
from pathlib import Path
N=128; B=8; sigma=.15; x=np.linspace(.05,1,64)
models={'geometry':np.array([x, x**.5,x**2,np.sin(x*np.pi/2)]),'cooling':np.array([np.exp(-x),np.exp(-3*x),1/(1+2*x),np.maximum(1-x,0)]),'signal':np.array([1/(1+x*x),1/(1+9*x*x),x/(.2+x),np.exp(-4*x*x)]),'population':np.array([x,np.exp(x-1),x/(.2+x),1/(1+np.exp(-10*(x-.5)))]),'circuit':np.array([1-np.exp(-x),1-np.exp(-4*x),np.exp(-2*x),np.exp(-x)*np.cos(8*x)])}
rows=[]
for seed in range(13013,13021):
 rng=np.random.default_rng(seed)
 for domain,base in models.items():
  for f in range(8):
   p=base*rng.uniform(.8,1.2,(4,1))+rng.normal(0,.05,(4,1)); truth=np.arange(N)%4; noise=rng.normal(0,sigma,(N,B)); random=rng.integers(0,64,(N,B)); outside=2+np.sin(13*x)
   for ood in [False,True]:
    for adaptive in [False,True]:
     t=time.process_time(); log=np.zeros((N,4))
     for j in range(B):
      w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True)
      idx=(w@(p*p)-(w@p)**2).argmax(1) if adaptive else random[:,j]
      q=p[:,idx].T; y=(outside[idx] if ood else q[np.arange(N),truth])+noise[:,j]; log-=.5*((q-y[:,None])/sigma)**2
     w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); acc=w.max(1)>=.95; ok=(w.argmax(1)==truth)&(not ood)
     rows.append([seed,domain,ood,adaptive,int(ok.sum()),int(acc.sum()),int((acc&~ok).sum()),time.process_time()-t])
out={'rows':rows,'columns':['seed','domain','ood','adaptive','correct','accepted','wrong_accepted','cpu_seconds']}; Path(__file__).with_name('rsi_geo013_results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
for d in models:
 for a in [False,True]:
  print(d,a,[(o,np.array([r[4:] for r in rows if r[1]==d and r[2]==o and r[3]==a]).sum(0).tolist()) for o in [False,True]])