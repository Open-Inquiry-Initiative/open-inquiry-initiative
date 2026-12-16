import numpy as np,json,time
# Frozen maximin rule; new supplied candidate families, unit directions.
def pred(a,f):
 x=np.cos(a); y=np.sin(a)
 if f=='anisotropic': return np.stack([np.sqrt(k*x*x+(2-k)*y*y) for k in [.25,.75,1.25,1.75]],-1)
 if f=='angular': return np.stack([1+.3*np.cos(2*a+p) for p in [0,.7,1.4,2.1]],-1)
 return np.stack([1+k*np.sin(4*a) for k in [-.3,-.1,.1,.3]],-1)
rows=[]
for f in ['anisotropic','angular','fourfold']:
 t=time.process_time(); pool=np.linspace(0,np.pi/2,128); p=pred(pool,f); score=np.min(abs(p[:,:,None]-p[:,None,:])+10*np.eye(4),axis=(1,2)); angle=float(pool[np.argmax(score)]); overhead=time.process_time()-t
 for s in [.05,.15]:
  for mode in ['random','diagonal','selected']:
   t=time.process_time(); counts=np.zeros(8,dtype=int)
   for seed in range(16):
    rng=np.random.default_rng(seed); n=1024; truth=np.tile(np.arange(4),n//4); noise=rng.normal(0,s,(n,8)); a=rng.uniform(0,np.pi/2,(n,8)) if mode=='random' else np.full((n,8),np.pi/4 if mode=='diagonal' else angle); q=pred(a,f); y=np.take_along_axis(q,np.broadcast_to(truth[:,None,None],(n,8,1)),axis=2)[...,0]+noise; counts+=(np.argmin(np.cumsum((q-y[...,None])**2,axis=1),axis=-1)==truth[:,None]).sum(0)
   rows.append(dict(family=f,noise=s,mode=mode,angle_deg=angle*180/np.pi,selection_cpu_seconds=overhead,correct=counts.tolist(),cpu_seconds=time.process_time()-t))
r=dict(trials_per_condition=16384,budget=8,selection_evaluations_per_family=512,rows=rows); print(json.dumps(r,indent=2))
