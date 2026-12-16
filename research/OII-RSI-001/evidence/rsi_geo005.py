import numpy as np, json, time
N=2048; B=8; seeds=range(16)
def pred(a):
 x=np.abs(np.stack([np.cos(a),np.sin(a)],-1)); return np.stack([x.sum(-1),np.linalg.norm(x,axis=-1),(x**4).sum(-1)**.25,x.max(-1)],-1)
t=time.process_time(); pool=np.linspace(0,np.pi/2,128,endpoint=True); p=pred(pool); score=np.min(np.abs(p[:, :,None]-p[:,None,:])+np.eye(4)[None]*10,axis=(1,2)); angle=float(pool[np.argmax(score)]); overhead=time.process_time()-t
out=[]
for s in [.01,.05,.15]:
 for mode in ['random','diagonal','selected']:
  t=time.process_time(); counts=np.zeros(B,dtype=int)
  for seed in seeds:
   rng=np.random.default_rng(seed); truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,s,(N,B)); a=rng.uniform(0,2*np.pi,(N,B)) if mode=='random' else np.full((N,B),np.pi/4 if mode=='diagonal' else angle); q=pred(a); y=np.take_along_axis(q,np.broadcast_to(truth[:,None,None],(N,B,1)),axis=2)[...,0]+noise; counts+=(np.argmin(np.cumsum((q-y[...,None])**2,axis=1),axis=-1)==truth[:,None]).sum(0)
  out.append(dict(noise=s,mode=mode,correct=counts.tolist(),accuracy=(counts/(N*len(seeds))).tolist(),cpu_seconds=time.process_time()-t))
r=dict(seeds=list(seeds),trials_per_condition=N*len(seeds),budget=B,pool_size=len(pool),selection_model_evaluations=4*len(pool),selected_angle_degrees=angle*180/np.pi,selection_cpu_seconds=overhead,results=out); print(json.dumps(r,indent=2))
