import numpy as np, json, time
start=time.process_time()
names=['coordinate_x','L1','L2','Linf','L4','absolute_position']
def features(a,b):
 d=b-a; z=np.abs(d)
 return np.column_stack([z[:,0],z.sum(1),np.linalg.norm(d,axis=1),z.max(1),(z**4).sum(1)**.25,np.linalg.norm(b,axis=1)])
results={}; selections={n:0 for n in names}; costs=[]
for seed in range(32):
 r=np.random.default_rng(seed)
 a=r.normal(size=(256,3)); d=r.normal(size=(256,3)); d[:,1:]*=.05; b=a+d
 y=np.linalg.norm(d,axis=1)*(1+r.normal(0,.01,256)); X=features(a,b)
 k=(X*y[:,None]).sum(0)/(X*X).sum(0)
 err=np.sqrt(np.mean((X*k-y[:,None])**2,axis=0))/np.sqrt(np.mean(y*y)); j=int(err.argmin()); selections[names[j]]+=1
 for label in ['unseen','rotation','translation','scale','permutation','4D','32D','L1_target']:
  dim=int(label[:-1]) if label.endswith('D') else 3
  a=r.normal(size=(1024,dim)); d=r.normal(size=a.shape)
  if label=='rotation': d=d@np.linalg.qr(r.normal(size=(3,3)))[0]
  if label=='translation': a+=100
  if label=='scale': d*=100
  if label=='permutation': d=d[:,[2,0,1]]
  target=np.abs(d).sum(1) if label=='L1_target' else np.linalg.norm(d,axis=1)
  pred=features(a,a+d)[:,j]*k[j]; e=np.abs(pred-target)/target
  results.setdefault(label,[]).append([float(e.mean()),float(e.max()),int((e>.05).sum())])
print(json.dumps({'selection':selections,'tests':{l:{'mean_relative_error':float(np.mean(np.array(v)[:,0])),'max_relative_error':float(np.max(np.array(v)[:,1])),'rejected':int(np.sum(np.array(v)[:,2]))} for l,v in results.items()},'cpu_seconds':time.process_time()-start},indent=2))
