import numpy as np,json,time
from pathlib import Path
# Fixed grid; train shortlist 5, validation selects one, test only reports.
rng=np.random.default_rng(11011); N=128; B=8; sigma=.15; grid=np.linspace(0,np.pi/2,64)
policies=[(a,b,c) for a in [0,.25,.5,.75,1] for b in [0,.25,.5,.75,1] for c in [.5,1,2]]
pairs=np.array([(i,j) for i in range(4) for j in range(i+1,4)])
rows=[]; start=time.process_time()
for f in range(48):
 p=1+rng.normal(0,.18,(4,5))@np.stack([np.ones(64),np.cos(2*grid),np.sin(2*grid),np.cos(4*grid),np.sin(4*grid)])
 truth=np.tile(np.arange(4),N//4); noise=rng.normal(0,sigma,(N,B)); diff=(p[pairs[:,0]]-p[pairs[:,1]])**2; row=[]
 for a,b,c in policies:
  t=time.process_time(); log=np.zeros((N,4))
  for j in range(B):
   w=np.exp(a*(log-log.max(1,keepdims=True))); w/=w.sum(1,keepdims=True)
   v=w@(p*p)-(w@p)**2; pw=w[:,pairs[:,0]]*w[:,pairs[:,1]]; z=pw@np.minimum(diff,c*sigma**2); z/=np.maximum(pw.sum(1,keepdims=True),1e-15)
   score=(1-b)*v/np.maximum(v.max(1,keepdims=True),1e-15)+b*z/np.maximum(z.max(1,keepdims=True),1e-15)
   q=p[:,score.argmax(1)].T; y=q[np.arange(N),truth]+noise[:,j]; log-=.5*((q-y[:,None])/sigma)**2
  w=np.exp(log-log.max(1,keepdims=True)); w/=w.sum(1,keepdims=True); ok=w.argmax(1)==truth; acc=w.max(1)>=.95
  row.append([int(ok.sum()),int(acc.sum()),int((acc&~ok).sum()),time.process_time()-t])
 rows.append(row)
r=np.array(rows); train=r[:12].sum(0); val=r[12:24].sum(0); test=r[24:].sum(0); utility=lambda x:x[:,1]-5*x[:,2]
shortlist=sorted(range(75),key=lambda i:(-utility(train)[i],i))[:5]; winner=max(shortlist,key=lambda i:(utility(val)[i],-i)); controls=[policies.index((1,0,1)),policies.index((1,.5,1))]
out=dict(seed=11011,policies=policies,shortlist=shortlist,winner=winner,controls=controls,train=train.tolist(),validation=val.tolist(),test=test.tolist(),rows=rows,columns=['correct','accepted','wrong_accepted','cpu_seconds'],cpu_seconds=time.process_time()-start)
Path(__file__).with_name('rsi_geo011_results.json').write_text(json.dumps(out,indent=2)+'\n')
for i in [winner]+controls: print(i,policies[i],test[i],utility(test)[i])
print('shortlist',shortlist,'cpu',out['cpu_seconds'])