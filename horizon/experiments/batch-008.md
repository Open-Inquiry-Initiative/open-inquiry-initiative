# Batch 008 — Epistemic lock-in
2026-12-23. Exact dynamic programming executed in ChatGPT container; CPU 0.015705525 s; available RAM before and after 0.7992048131527635; assertions passed. No Codex.
Prior B=.1; true B; diagnostic positive probability .8 under B and .2 under A; routine observations uninformative. Posterior crosses .5 when net positive diagnostic count reaches 2. Absorbing first passage, not permanent correct identification. Exploration probabilities fixed, not learned. Periodic audit every tenth opportunity.
Rows [n,none,5%,10%,20%,audit]: [[10,0,0.05533940986755884,0.17152918998225347,0.42476144389712267,0],[25,0,0.2359612961257113,0.5176652283636526,0.8150737020378007,0.64],[50,0,0.5134466027037863,0.808308947971587,0.9641722638845086,0.8448],[100,0,0.8049528476766565,0.9623109210314817,0.9978367021608547,0.9810362368]]
Under true A, unlimited diagnostic first passage probability (.2/.8)^2=.0625, analytical only.
Reproduction:
```python
def run(schedule):
    states={0:1.}; hit=0.
    for q in schedule:
        nxt={}
        for s,w in states.items():
            for t,v in [(s,w*(1-q)),(s+1,w*q*.8),(s-1,w*q*.2)]:
                if t>=2: hit+=v
                else: nxt[t]=nxt.get(t,0)+v
        states=nxt
    assert abs(hit+sum(states.values())-1)<1e-10
    return hit
for n in [10,25,50,100]:
    print(n,[run([q]*n) for q in [0,.05,.1,.2]],run([float(i%10==0) for i in range(1,n+1)]))
```
Synthetic fixture; no autonomous agents. Independent reproduction and full raw archive transfer pending. Proposed next: endogenous experiment selection, resource costs, confirmation bias and protected exploration.