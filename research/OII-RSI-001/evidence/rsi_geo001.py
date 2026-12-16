import numpy as np
from itertools import combinations_with_replacement
rng=np.random.default_rng(42)
def sample(n):
 a,b=rng.uniform(.1,10,(2,n)); return np.column_stack((a,b,np.hypot(a,b)))
terms=[()]+[(i,) for i in range(3)]+list(combinations_with_replacement(range(3),2))
def features(x): return np.column_stack([np.prod(x[:,t],axis=1) if t else np.ones(len(x)) for t in terms])
x=sample(256); f=features(x); scales=np.linalg.norm(f,axis=0); _,s,v=np.linalg.svd(f/scales,full_matrices=False); w=v[-1]/scales; w/=w[-1]
print('terms',terms,'coefficients',w,'singular values',s)
for name,x in [('heldout',sample(10000)),('scaled',sample(10000)*100),('swapped',sample(10000)[:,[1,0,2]])]:
 residual=np.abs(features(x)@w)/np.sum(x*x,axis=1); print(name,len(x),residual.max(),np.mean(residual<1e-9))
for name,fn in [('spherical',lambda a,b:np.arccos(np.cos(a)*np.cos(b))),('hyperbolic',lambda a,b:np.arccosh(np.cosh(a)*np.cosh(b)))]:
 a,b=rng.uniform(.2,1,(2,10000)); x=np.column_stack((a,b,fn(a,b))); residual=np.abs(features(x)@w)/np.sum(x*x,axis=1); print(name,len(x),np.min(residual),np.median(residual),np.mean(residual>1e-9))
