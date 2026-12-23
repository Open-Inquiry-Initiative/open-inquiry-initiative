# Batch 009 — Economics of curiosity
2026-12-23. Exact expectation recurrence executed in ChatGPT container. CPU 0.020857178 s; available RAM before and after .7979425493; four assertions passed. No Codex.
Exploration costs one step; discovery permanently unlocks productivity r on subsequent steps; exploration stops after discovery. Fixed exploration probability q before discovery. Known stationary parameters, no learning or implementation delay.
At T=500, p=.05,r=3, expected rewards for q=0,.05,.1,.2,.5,1: 500,914.566524,1114.260182,1281.445506,1400.000318,1440.000000. At T=10: 10,9.729094,9.466255,8.964057,7.632962,5.924216. Rare discovery p=.01,r=3 at T=500: 500,592.883583,673.395784,804.262380,1040.785931,1201.971145. Negative control p=.05,r=1 at T=500: 500,485.721135,481.631437,480.131410,480.000064,480.000000.
Grid of 101 fixed q values: optimum q=0 at T=10 all conditions; q=1 at T=50 for p=.05,r=3 only; q=1 at T=100,500 for r=3 both p; q=0 for all negative controls. Not globally optimal adaptive policy. Independent reproduction pending. Full raw archive transfer pending.
Equivalent reproduction code:
```python
import json
def evaluate(T,q,p,r):
    u=1.; found=0.; reward=0.
    for _ in range(T):
        reward+=u*(1-q)+found*r
        hit=u*q*p;u-=hit;found+=hit
    return dict(reward=reward,discovery=found)
for T in [10,50,100,500]:
    for p,r in [(.05,3),(.01,3),(.05,1)]:
        print(T,p,r,[evaluate(T,q,p,r) for q in [0,.05,.1,.2,.5,1]])
assert evaluate(100,0,.05,3)['reward']==100
assert evaluate(100,1,0,3)['reward']==0
assert abs(evaluate(100,.2,.05,3)['discovery']-(1-.99**100))<1e-12
assert all(evaluate(100,q,.05,1)['reward']<=100+1e-10 for q in [0,.05,.1,.2,.5,1])

```
