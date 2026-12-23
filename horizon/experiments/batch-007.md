# Batch 007 — Evidence genealogy
2026-12-23. Executed in ChatGPT container, no Codex. CPU 0.00028297 s; available RAM before/after 0.79766606. Six assertions passed. Independent reproduction pending.
Equal binary priors, symmetric source accuracy p=.8, exact copies. Generation g has n=2**g reports. Naive posterior 1/(1+4**(-n)); provenance-aware posterior .8. At n=8 naive .9999847414437646; expected Brier loss .1999938968103294 versus .16 aware. At n=64 naive rounds to 1 in floating point.
Conflict: independent positive and negative sources, n positive copies; naive posterior 1/(1+4**(1-n)), aware .5.
Uncertain ancestry: second report copies first with probability q, otherwise independent. a=q*.8+(1-q)*.64; b=q*.2+(1-q)*.04. Agreement posterior a/(a+b). At q=0,.25,.5,.75,1: .9411764705882353,.8947368421052632,.8571428571428571,.8260869565217391,.8. Expected calibrated Brier loss (a+b)*posterior*(1-posterior)+(1-a-b)*.25; naive loss a*(1-16/17)**2+b*(16/17)**2+(1-a-b)*.25. Calibrated <= naive across grid.
Minimal reproduction:
```python
for g in range(7):
 n=2**g; x=1/(1+4.0**(-n)); print(g,n,x,.8,.8*(1-x)**2+.2*x*x)
for n in [1,2,4,8,16,32]: print(n,1/(1+4.0**(1-n)),.5)
for q in [0,.25,.5,.75,1]:
 a=q*.8+(1-q)*.64; b=q*.2+(1-q)*.04; x=a/(a+b)
 assert (a+b)*x*(1-x)<=a*(1-16/17)**2+b*(16/17)**2+1e-12
 print(q,x)
```
Synthetic exact calculations, not deployed agent trials. Conservative strategy assumes a qualified original source and declines to count unverified copies. Full raw artifact transfer and prior batch archive remain pending.