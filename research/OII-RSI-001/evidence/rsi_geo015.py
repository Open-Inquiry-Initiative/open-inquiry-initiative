import numpy as np, json, math
rng=np.random.default_rng(15015)
rows=[]
for n in [1,4,16,64,256]:
 for d in [0,.1,.25,.5,1,2]:
  counts=[]
  for seed in range(8):
   y=rng.integers(0,2,4096); z=(2*y-1)*d*math.sqrt(n)/2+rng.normal(size=len(y)); pred=z>0
   counts.append(int((pred==y).sum()))
  rows.append(dict(n=n,d=d,correct=sum(counts),trials=32768,theory=.5*(1+math.erf(d*math.sqrt(n)/(2*math.sqrt(2)))),counts=counts))
with open('/mnt/data/rsi_geo015_results.json','w') as f: json.dump(rows,f,indent=2)
for n in [1,4,16,64,256]: print(n,[round(r['correct']/r['trials']*100,2) for r in rows if r['n']==n])