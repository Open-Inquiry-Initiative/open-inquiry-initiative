import numpy as np,json,time
# Frozen protocol: learn policy ranking on 12 families, test on 24 disjoint families.
# Four supplied smooth response functions per family; known Gaussian noise.
T=time.process_time(); rng=np.random.default_rng(701); grid=np.linspace(0,np.pi/2,64); B=8; N=512; sigma=.15
policies=['random','maximin','variance','posterior']; results=[]
for f in range(36):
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
# Prespecified utility: correct accepted minus 4x wrong accepted, minus selection score cost / 100000.
def utility(r): return r['accepted']-5*r['wrong_accepted']-r['selection_scores']/100000
history=[]
for k in [3,6,12]: history.append(max(policies,key=lambda p:sum(utility(r[p]) for r in results[:k])))
held={p:{k:sum(r[p][k] for r in results[12:]) for k in results[0][p]} for p in policies}
print(json.dumps(dict(protocol='12 training / 24 heldout families',trials_per_family=N,budget=B,history=history,heldout=held,rows=results,cpu=time.process_time()-T),indent=2))