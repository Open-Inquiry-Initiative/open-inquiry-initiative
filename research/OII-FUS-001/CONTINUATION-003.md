# Continuation 003 — 2026-11-28
Container inspection: FreeGS and FreeGSNKE absent; NumPy and SciPy present. Specialized benchmark remains blocked by missing dependencies; installation not attempted.
## Executed generic verifier prototype
```python
import numpy as np
from scipy.sparse import diags, eye, kron
from scipy.sparse.linalg import spsolve
n=31; h=1/(n+1); x=np.arange(1,n+1)*h
D=diags([-np.ones(n-1),2*np.ones(n),-np.ones(n-1)],[-1,0,1])/h**2
A=(kron(D,eye(n))+kron(eye(n),D)).tocsr()
u=(np.sin(np.pi*x[:,None])*np.sin(np.pi*x[None,:])).ravel()
b=2*np.pi**2*u; v=spsolve(A,b)
def verify(w):
    if w.shape!=b.shape or not np.isfinite(w).all(): return False
    return bool(np.linalg.norm(A@w-b)/np.linalg.norm(b)<=1e-9)
a=v.copy(); a[100]+=1e-3
z=v.copy(); z[0]=np.nan
for name,w,expected in [('clean',v,True),('scaled',v*1.01,False),('local corruption',a,False),('zero',np.zeros_like(v),False),('nan',z,False),('truncated',v[:-1],False)]:
    result=verify(w)
    print(name,result,result==expected)
    assert result==expected
print('clean residual',np.linalg.norm(A@v-b)/np.linalg.norm(b))
```
Observed: clean accepted; scaled, local corruption, zero, NaN, truncated rejected. 6/6 expected outcomes. Clean residual 2.7047848384576136e-14. Zero false accepts among five synthetic faults; no statistical generalization. Threshold selected for this toy problem, not qualified for fusion. Shared operator and forcing are trusted; correlated errors, malicious inputs, conditioning, physical validation and independent replay remain untested. Not integrated into Hydra. G00/G01/G04/G09 remain open. Next: obtain pinned solver in authorized environment and independently reproduce published benchmark.