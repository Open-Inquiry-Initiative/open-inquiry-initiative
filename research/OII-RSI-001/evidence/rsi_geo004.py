import numpy as np, json, time
start=time.process_time()
# Frozen design: distinguish L1,L2,L4,Linf in 2D with noisy unit-scale observations.
# Fixed diagnostic direction is the diagonal; random control uses uniform angle.
# Classify by cumulative squared residual; all four candidates evaluated equally.
N=2048; B=8; sigmas=[.01,.05,.15]; out=[]
def predictions(x):
 return np.stack([np.sum(abs(x),axis=-1),np.linalg.norm(x,axis=-1),np.sum(x**4,axis=-1)**.25,np.max(abs(x),axis=-1)],axis=-1)
for s in sigmas:
 for strategy in ['random','diagonal']:
  rng=np.random.default_rng(42); truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,s,(N,B)); angles=rng.uniform(0,2*np.pi,(N,B)) if strategy=='random' else np.full((N,B),np.pi/4)
  p=predictions(np.stack([np.cos(angles),np.sin(angles)],axis=-1)); y=np.take_along_axis(p,truth[:,None,None].repeat(B,axis=1),axis=2)[...,0]+noise
  scores=np.cumsum((p-y[...,None])**2,axis=1); correct=np.argmin(scores,axis=-1)==truth[:,None]
  out.append(dict(noise=s,strategy=strategy,accuracy=correct.mean(axis=0).tolist(),observations=N*B,model_evaluations=N*B*4))
result=dict(trials_per_condition=N,budget=B,results=out,cpu_seconds=time.process_time()-start)
print(json.dumps(result,indent=2)); open('/mnt/data/rsi_geo004_results.json','w').write(json.dumps(result,indent=2))
