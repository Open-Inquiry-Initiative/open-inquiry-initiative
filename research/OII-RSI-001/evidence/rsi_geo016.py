import numpy as np,json,time
start=time.process_time(); rows=[]
for seed in range(16016,16024):
 rng=np.random.default_rng(seed)
 for d in [0,.1,.25,.5,1,2]:
  N=4096; B=256; truth=rng.integers(0,2,N); x=rng.normal(size=(N,B))+(truth[:,None]-.5)*d
  ll=d*np.cumsum(x,axis=1); hit=np.abs(ll)>=np.log(19); accepted=hit.any(1); stop=np.where(accepted,hit.argmax(1)+1,B); pred=ll[np.arange(N),stop-1]>0
  fixed=np.abs(ll[:,-1])>=np.log(19); fp=ll[:,-1]>0
  rows.append(dict(seed=seed,d=d,n=N,adaptive=[int(accepted.sum()),int((accepted&(pred!=truth)).sum()),int(stop.sum())],fixed=[int(fixed.sum()),int((fixed&(fp!=truth)).sum()),N*B]))
out=dict(rows=rows,cpu_seconds=time.process_time()-start,threshold=float(np.log(19)),budget=256);open('/mnt/data/rsi_geo016_results.json','w').write(json.dumps(out,indent=2)+'\n')
for d in [0,.1,.25,.5,1,2]:
 r=[x for x in rows if x['d']==d];print(d,np.sum([x['adaptive'] for x in r],axis=0),np.sum([x['fixed'] for x in r],axis=0))
print(out['cpu_seconds'])