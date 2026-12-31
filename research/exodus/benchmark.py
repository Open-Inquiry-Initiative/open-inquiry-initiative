import random,json,time
def run():
    mem=dict((l.split(':')[0],int(l.split()[1])) for l in open('/proc/meminfo') if l.startswith(('MemTotal:','MemAvailable:')))
    reserve=mem['MemAvailable']/mem['MemTotal']
    if reserve<.25: raise RuntimeError('RAM guard')
    start=time.process_time(); rows=[]
    for survival in (1,.5,.1,.01):
      for correlated in (False,True):
       for truth in (0,1):
        rng=random.Random(20261230); counts=dict(correct=0,wrong=0,abstain=0)
        for _ in range(2000):
          shared=rng.random()<survival
          records=[(shared if correlated else rng.random()<survival) for i in range(12)]
          votes=[truth if rng.random()>=.05 else 1-truth for present in records if present]
          similarities=[rng.random()<survival for i in range(12)]
          a=votes.count(0); b=votes.count(1)
          pred=0 if a>=3 and b==0 else 1 if b>=3 and a==0 else None
          counts['abstain' if pred is None else 'correct' if pred==truth else 'wrong']+=1
        rows.append(dict(survival=survival,correlated=correlated,truth=truth,**counts))
    return dict(seed=20261230,trials=32000,initial_ram_available_fraction=reserve,cpu_seconds=time.process_time()-start,rows=rows)
if __name__=='__main__': print(json.dumps(run(),indent=2))
