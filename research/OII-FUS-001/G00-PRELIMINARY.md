# G00 preliminary / G01 precursor — 2026-11-28
FreeGS 0.8.2 documentation https://freegs.readthedocs.io/en/stable/generated/freegs.html identifies LGPL-3.0-or-later. FreeGSNKE https://docs.freegsnke.com/ is a related time-dependent candidate. Neither installed in execution container. NumPy 2.3.5, SciPy 1.17.0 available. Full licensing and prior-art audit pending.
## Executed generic numerical smoke test
Manufactured solution of negative Laplacian on unit square with zero Dirichlet boundary, u=sin(pi*x)sin(pi*y). This is not a plasma simulation or a published fusion benchmark. Observed interior grid n: max absolute error; relative residual:
15: 0.003218964440078853; 6.930930723192541e-15
31: 0.0008035776793671179; 2.7047848384576136e-14
63: 0.0002008218096949399; 1.1228458337648188e-13
127: 5.020091590934861e-05; 4.66186047472603e-13
Reproduction:
```python
import numpy as np
from scipy.sparse import diags,eye,kron
from scipy.sparse.linalg import spsolve
for n in [15,31,63,127]:
    h=1/(n+1)
    x=np.arange(1,n+1)*h
    u=np.sin(np.pi*x[:,None])*np.sin(np.pi*x[None,:])
    D=diags([-np.ones(n-1),2*np.ones(n),-np.ones(n-1)],[-1,0,1])/h**2
    A=kron(D,eye(n))+kron(eye(n),D)
    b=2*np.pi**2*u.ravel()
    v=spsolve(A.tocsr(),b)
    print(n,np.max(abs(v-u.ravel())),np.linalg.norm(A@v-b)/np.linalg.norm(b))
```
Approximately second-order convergence. No independent replay yet. G00 and G01 remain open. Next: qualify pinned specialized solver and published equilibrium benchmark, then compare verified orchestration runs. No Hydra or Reality OS integration executed.
