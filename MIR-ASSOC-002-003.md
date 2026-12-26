# MIR-ASSOC-002/003 — exploratory multi-seed drift sensitivity
2026-12-26. Actual execution in ChatGPT container, NumPy 2.3.5. 30 seeds 20261226–20261255, 8 contexts, 32 outcomes, 12000 training samples per seed, 12000 held-out samples per seed per drift. 2,160,000 test observations, 6,480,000 model-observation evaluations. CPU 3.0523 seconds; minimum sampled available RAM 78.9189%, sampled after each condition, not continuous. Not operator tower. Not independent replication.
| Drift | Context top5 | 95% t CI half-width | Frequency top5 | Context logloss | Frequency logloss | Context Brier |
|---|---:|---:|---:|---:|---:|---:|
|0|.666917|.010717|.329817|2.461746|3.275464|.871710|
|.2|.562572|.008245|.293731|2.958013|3.359827|.911718|
|.4|.456506|.008887|.257186|3.454028|3.446082|.951378|
|.6|.354200|.010830|.223300|3.945357|3.529397|.990607|
|.8|.247819|.014816|.186089|4.448063|3.617205|1.030543|
|1|.144856|.018035|.152231|4.940145|3.699389|1.070062|
Uniform expected top5=.15625, logloss=3.465736, Brier=.96875. Uniform accuracy analytic, not sampled. CI across seeds, approximate pointwise t intervals. Drift is a mixture with a circularly shifted outcome distribution, not human personality change. Parameters selected by assistant; no separately frozen preregistration. This is a constructed failure mode, not evidence of human predictability or actual deployment.

## Reproduction core
```python
import numpy as np
for seed in range(20261226,20261256):
 r=np.random.default_rng(seed); c,k,n=8,32,12000
 p=r.dirichlet(np.full(k,.3),size=c)
 def sample(q):
  x=r.integers(c,size=n); y=(r.random(n)[:,None]>q[x].cumsum(1)).sum(1); return x,y
 x,y=sample(p); counts=np.ones((c,k)); np.add.at(counts,(x,y),1)
 models={'uniform':np.full((c,k),1/k),'frequency':np.tile(counts.sum(0)/counts.sum(),(c,1)),'context':counts/counts.sum(1,keepdims=True)}
 for d in np.linspace(0,1,6):
  a,b=sample((1-d)*p+d*np.roll(p,1,axis=1))
  for m,q in models.items():
   z=q[a]; actual=z[np.arange(n),b]; top=np.argsort(-z,axis=1)[:,:5]
   acc=5/k if m=='uniform' else np.mean(np.any(top==b[:,None],axis=1))
   print(seed,d,m,acc,-np.log(actual).mean(),np.mean((z*z).sum(1)-2*actual+1))
```
Next: preregister alternative drift families, missing context, calibration and abstention. Historical lineage and deployment hypotheses unchanged.
