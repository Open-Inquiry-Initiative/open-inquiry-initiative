import numpy as np,json,time
# Fixed finite combinations of posterior weighting and separation scoring.
# Select on 12 families, evaluate on 24 disjoint families; no tuning after test.
rng=np.random.default_rng(10010); N=256; B=8; sigma=.15; grid=np.linspace(0,np.pi/2,64)
policies=[(a,b) for a in [0.,.5,1.] for b in [0.,.5,1.]]; rows=[]
for f in range(36):
 p=1+rng.normal(0,.18,(4,5))@np.stack([np.ones(64),np.cos(2*grid),np.sin(2*grid),np.cos(4*grid),np.sin(4*grid)])
 truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,sigma,(N,B)); row=[]
 pairs=np.array([(i,j) for i in range(4) for j in range(i+1,4)]); diff=(p[pairs[:,0]]-p[pairs[:,1]])**2
 for a,b in policies:
  t=time.process_time(); log=np.zeros((N,4))
  for j in range(B):
   w=np.exp(a*(log-log.max(1,keepdims=True))); w/=w.sum(1,keepdims=True)
   v=w@(p*p)-(w@p)**2; pw=w[:,pairs[:,0]]*w[:,pairs[:,1]]; z=pw@np.minimum(diff, sigma**2); z/=np.maximum(pw.sum(1,keepdims=True),1e-15)
   score=(1-b)*v/np.maximum(v.max(1,keepdims=True),1e-15)+b*z/np.maximum(z.max(1,keepdims=True),1e-15)
   q=p[:,score.argmax(1)].T; y=q[np.arange(N),truth]+noise[:,j]; log-=.5*((q-y[:,None])/sigma)**2
  w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); ok=w.argmax(1)==truth; acc=w.max(1)>=.95
  row.append([int(ok.sum()),int(acc.sum()),int((acc&~ok).sum()),time.process_time()-t])
 rows.append(row)
r=np.array(rows); train=r[:12].sum(0); test=r[12:].sum(0); utility=lambda x:x[:,1]-5*x[:,2]; winner=int(utility(train).argmax()); baseline=policies.index((1.,0.)); out=dict(seed=10010,policies=policies,train=train.tolist(),test=test.tolist(),winner=winner,baseline=baseline,rows=rows,columns=['correct','accepted','wrong_accepted','cpu_seconds']);print(json.dumps(out,indent=2))
