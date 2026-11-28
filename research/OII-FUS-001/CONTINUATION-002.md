# Continuation 002
2026-11-28. G00/G01 remain open. Fresh process replay of G00-PRELIMINARY.md reproduced all four reported errors and residuals exactly at reported precision. Observed orders 2.002087242823707, 2.000521533820156, 2.0001303663686127.
## Cross-solver manufactured benchmark
Generic Poisson equation, not a fusion model. Use the same matrix A and grid x as G00-PRELIMINARY.md, replacing solution and forcing with:
```python
from scipy.sparse.linalg import cg
u=np.sin(np.pi*x[:,None])*np.sin(2*np.pi*x[None,:])+0.3*np.sin(3*np.pi*x[:,None])*np.sin(4*np.pi*x[None,:])
b=(5*np.pi**2*np.sin(np.pi*x[:,None])*np.sin(2*np.pi*x[None,:])+0.3*25*np.pi**2*np.sin(3*np.pi*x[:,None])*np.sin(4*np.pi*x[None,:])).ravel()
A=A.tocsr()
v=spsolve(A,b)
w,info=cg(A,b,rtol=1e-10)
print(n,np.max(abs(v-u.ravel())),np.max(abs(v-w)),info,np.linalg.norm(A@w-b)/np.linalg.norm(b))
```
n, max analytical error, direct/CG max difference, CG status, CG relative residual:
15, 0.021092870453288226, 3.219646771412954e-15, 0, 1.8442647604824993e-14
31, 0.005293662451760772, 1.2934098236883074e-14, 0, 2.975433271422158e-13
63, 0.001325605746607117, 6.111777750561487e-14, 0, 5.835919016243838e-12
127, 0.00033144333935175574, 2.3303581286882036e-13, 0, 8.266535052519835e-11
All CG runs converged. Shared discretization and SciPy environment limit independence; manufactured forcing is unusually simple. No physical validity, specialized solver qualification, Hydra integration or independent hardware verification claimed. Next: pinned published equilibrium benchmark and licensing review.