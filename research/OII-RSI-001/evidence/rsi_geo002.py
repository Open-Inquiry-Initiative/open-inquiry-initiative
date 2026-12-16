import numpy as np
from time import process_time
start=process_time()
# Prespecified additive, permutation-symmetric squared-distance model.
# Fit one shared coefficient from 2D/3D data; compare against dimension-specific fits.
for noise in [0, .001, .01]:
 results=[]
 for seed in range(32):
  rng=np.random.default_rng(seed)
  def sample(d,n): return rng.uniform(-10,10,(n,d))
  X=[]; Y=[]
  for d in [2,3]:
   x=sample(d,256); s=np.sum(x*x,axis=1); y=np.sqrt(s)*(1+rng.normal(0,noise,len(s))); X.extend(s); Y.extend(y*y)
  X=np.array(X); Y=np.array(Y); k=X@Y/(X@X)
  row=[k]
  for d in [2,3,4,8,16,32]:
   x=sample(d,512); s=np.sum(x*x,axis=1); pred=np.sqrt(k*s); true=np.sqrt(s); row.append(np.mean(abs(pred/true-1)))
  # Fixed 5% relative residual gate; compare alternative norms on held-out 8D data.
  x=sample(8,512); pred=np.sqrt(k*np.sum(x*x,axis=1))
  for p in [1,2,4,np.inf]:
   y=np.linalg.norm(x,ord=p,axis=1); row.append(np.mean(abs(pred/y-1)>.05))
  results.append(row)
 a=np.array(results); print('noise',noise,'mean',a.mean(axis=0),'max error',a[:,1:7].max())
print('CPU seconds',process_time()-start)
