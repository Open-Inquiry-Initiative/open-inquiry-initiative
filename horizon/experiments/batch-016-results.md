# Batch 016 results
Actual container execution: 0.00299614 CPU seconds. 240 modeled hours, 50 workers, arrivals 10400. Static processed 4800, pending 5600, peak active 5620, mean completed delay 67.5, other worker-hours 9600. Reactive and current-arrival-informed (not true predictive) both processed 10400, no remaining backlog, peak active 100, peak deferred 2022, mean delay 6.435384615, reassignments 137, other worker-hours 6606. Conservation assertion every step. No actual evidence quality simulation, no host RAM qualification, independent reproduction pending. Earlier batch execution records require audit.
```python
from collections import deque
for policy in ['static','reactive','predictive']:
 pending=deque(); deferred=deque(); v=10; done=delay=total=0
 demand=[20]*30+[100]*30+[20]*60+[180]*20+[20]*100
 for t,a in enumerate(demand):
  total+=a; deferred.extend([t]*a)
  target=10
  if policy!='static':
   forecast=a if policy=='predictive' else (demand[t-1] if t else 20)
   target=min(45,max(5,(forecast+len(pending)//4+len(deferred)//8+1)//2))
  change=max(-5,min(5,target-v)); v+=change
  capacity=2*v-abs(change)
  limit=100 if policy!='static' else total
  while deferred and len(pending)<limit: pending.append(deferred.popleft())
  for _ in range(min(capacity,len(pending))):
   delay+=t-pending.popleft(); done+=1
  assert total==done+len(pending)+len(deferred)
 print(policy,done,len(pending),len(deferred),delay/done)
```
