import numpy as np,json,time
# Frozen protocol: learn policy ranking on 12 families, test on 24 disjoint families.
# Four supplied smooth response functions per family; known Gaussian noise.
T=time.process_time(); rng=np.random.default_rng(9009); grid=np.linspace(0,np.pi/2,64); B=8; N=512; sigma=.15
policies=['random','maximin','variance','posterior']; results=[]
for f in range(24):
 c=rng.normal(0,.18,(4,5)); p=1+c@np.stack([np.ones(64),np.cos(2*grid),np.sin(2*grid),np.cos(4*grid),np.sin(4*grid)])
 truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,sigma,(N,B)); random=rng.integers(64,size=(N,B)); row={}
 for policy in policies:
  t=time.process_time(); log=np.zeros((N,4)); cost=0
  if policy=='maximin': fixed=np.argmax(np.min(abs(p[:,None,:]-p[None,:,:])+10*np.eye(4)[:,:,None],axis=(0,1))); cost=256
  if policy=='variance': fixed=np.argmax(p.var(0)); cost=256
  for j in range(B):
   if policy=='random': a=random[:,j]
   elif policy=='posterior':
    w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); a=np.argmax(w@(p*p)-(w@p)**2,axis=1); cost+=N*256
   else: a=np.full(N,fixed)
   q=p[:,a].T; y=q[np.arange(N),truth]+noise[:,j]; log-=.5*((q-y[:,None])/sigma)**2
  w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); accepted=w.max(1)>=.95; correct=w.argmax(1)==truth
  row[policy]=dict(correct=int(correct.sum()),accepted=int(accepted.sum()),wrong_accepted=int((accepted&~correct).sum()),selection_scores=cost,cpu=time.process_time()-t)
 results.append(row)
# Frozen choices from GEO-008; no fitting on fresh families.
held={p:{k:sum(r[p][k] for r in results) for k in results[0][p]} for p in policies}
checks=[]
for budget in [0,256,1048576]:
 for penalty in [1,4,20]:
  chosen='posterior' if budget==1048576 else 'random'
  h=held[chosen]; b=held['random']; u=lambda r:r['accepted']-(penalty+1)*r['wrong_accepted']
  checks.append(dict(budget=budget,penalty=penalty,chosen=chosen,budget_pass=all(r[chosen]['selection_scores']<=budget for r in results),utility_delta=u(h)-u(b)))
gates=dict(all_budgets=all(c['budget_pass'] for c in checks),nonnegative_utility=all(c['utility_delta']>=0 for c in checks),posterior_fewer_wrong_accepted=held['posterior']['wrong_accepted']<held['random']['wrong_accepted'])
print(json.dumps(dict(seed=9009,heldout=held,checks=checks,gates=gates,rows=results,cpu=time.process_time()-T),indent=2))