import numpy as np,json,time
# Equal priors, Gaussian observations; costs are synthetic units.
# Fixed cost budget 64; stop at posterior .95. Compare three fixed sensors and max information/cost.
t=time.process_time(); rows=[]
for seed in range(17017,17025):
 for regime,cost in enumerate([[1,3,12],[1,2,4],[1,8,32]]):
  sig=np.array([2.,1.,.5]); cost=np.array(cost); rng=np.random.default_rng(seed+100*regime); N=4096
  truth=rng.choice([-1,1],N); noise=rng.normal(size=(64,N)); d=.5
  for policy,s in enumerate([0,1,2,int(np.argmax(1/sig**2/cost))]):
   ll=np.zeros(N); spent=np.zeros(N,int); active=np.ones(N,bool)
   for z in noise:
    active &= spent+cost[s]<=64
    if not active.any(): break
    ll[active]+=d*(truth[active]*d/2+sig[s]*z[active])/sig[s]**2; spent[active]+=cost[s]; active &= abs(ll)<np.log(19)
   acc=abs(ll)>=np.log(19); wrong=acc&(np.sign(ll)!=truth)
   rows.append(dict(seed=seed,regime=regime,policy=policy,sensor=s,accepted=int(acc.sum()),wrong=int(wrong.sum()),cost=int(spent.sum())))
out=dict(rows=rows,cpu_seconds=time.process_time()-t);open('/mnt/data/rsi_geo017_results.json','w').write(json.dumps(out,separators=(',',':'))+'\n')
for r in range(3):
 for p in range(4):
  a=[x for x in rows if x['regime']==r and x['policy']==p]; print(r,p,a[0]['sensor'],sum(x['accepted'] for x in a),sum(x['wrong'] for x in a),sum(x['cost'] for x in a)/32768)
print(out['cpu_seconds'])