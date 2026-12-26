# MIR-ASSOC-001 initial run
2026-12-26. Exploratory synthetic CPU experiment, not human evidence or independent replication. Host: ChatGPT computation environment, not operator tower. Initial available RAM 78.136%; continuous monitoring not performed. Phase II protocol preceded execution, but detailed drift parameters were selected by assistant and not separately preregistered.

Seed 20261226; 12,000 training samples and 12,000 fresh samples per condition; 8 contexts, 32 outcomes. Context-specific Dirichlet distributions (alpha 0.3). Drift is a 50/50 mixture of original and one-position circularly shifted probabilities. Laplace smoothing. Top-five ties resolved by NumPy argsort, so uniform baseline is a fixed tied ranking, not randomized per observation.

| Condition | Model | Top5 | Log loss | Brier |
|---|---|---:|---:|---:|
| Stable | Uniform | .125833 | 3.465736 | .968750 |
| Stable | Frequency | .299667 | 3.322093 | .959865 |
| Stable | Context | .656333 | 2.513252 | .878955 |
| Drift | Uniform | .121917 | 3.465736 | .968750 |
| Drift | Frequency | .228417 | 3.502701 | .969515 |
| Drift | Context | .387333 | 3.756218 | .974778 |

Context improves ranking under constructed conditions, but probability scores degrade below uniform under drift. This is not evidence about actual human predictability. Single seed; no uncertainty intervals yet; independent replay pending.

## Reproduction (Python 3, NumPy)
```python
import numpy as np
rng=np.random.default_rng(20261226)
n,c,k=12000,8,32
truth=rng.dirichlet(np.full(k,.3),size=c)
def sample(p):
    x=rng.integers(c,size=n)
    return x,np.array([rng.choice(k,p=p[i]) for i in x])
x,y=sample(truth)
counts=np.ones((c,k))
np.add.at(counts,(x,y),1)
models={'uniform':np.full((c,k),1/k),'frequency':np.tile(counts.sum(0)/counts.sum(),(c,1)),'context':counts/counts.sum(1,keepdims=True)}
for name,p in [('stable',truth),('drift',.5*truth+.5*np.roll(truth,1,axis=1))]:
    a,b=sample(p)
    for m,q in models.items():
        z=q[a]
        actual=z[np.arange(n),b]
        top=np.argsort(-z,axis=1)[:,:5]
        print(name,m,np.mean(np.any(top==b[:,None],axis=1)),-np.log(actual).mean(),np.mean((z*z).sum(1)-2*actual+1))
```
Next: frozen multi-seed protocol, randomized tie baseline, drift sensitivity and uncertainty intervals; test abstention. No real-person data.
