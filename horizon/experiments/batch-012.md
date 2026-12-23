# Batch 012 — Cost of curiosity
Actual Python execution: 24 environments, 101 fixed allocations each, three assertion groups passed, CPU 0.067839583 s. No target-host RAM measurement. Model: u=1 initially; each step reward u*(1-q)+(1-u)*r; u*=1-q*p; mean reward over T. p in [0,.001,.01,.05], r in [1,3], T in [20,100,500]. Scheduled comparator q=.05+.45*t/(T-1), not feedback-adaptive. For r=3,T=500,p=0,.001,.01,.05, best fixed q=0,0,1,1; best reward=1,1,2.403942289825449,2.8800000000008756. Fixed q=.05 rewards=.95,.9753628000396913,1.1857671651701658,1.829133047581779. Scheduled rewards=.725,.8386979298771511,1.5407957062824578,2.390438126114911. All r=1 controls favor zero exploration. No universal optimal budget established. Perfect discovery recognition, permanent gains, no false discoveries. Independent replication and raw file upload pending. Earlier batches require execution evidence reconciliation, not assumed verified.
## Minimal reproduction
```python
def reward(q,p,r,T):
    u=1.; total=0.
    for _ in range(T):
        total+=u*(1-q)+(1-u)*r
        u*=1-q*p
    return total/T
for p in [0,.001,.01,.05]:
    for r in [1,3]:
        for T in [20,100,500]:
            print(p,r,T,max((reward(i/100,p,r,T),-i) for i in range(101)))
```
