from itertools import product
from collections import Counter
import json

def simulate(initial, reserve_share, rate, upkeep, depreciation, recovery, shock, years):
    reserve=initial*reserve_share
    assets=initial-reserve
    service=0
    for t in range(1,years+1):
        reserve*=1+rate
        if t%10==0: assets*=1-shock
        need=assets*upkeep
        paid=min(reserve,need)
        reserve-=paid
        availability=paid/need if need else 0
        service+=assets*availability
        assets*=1-depreciation*(1-recovery*availability)
    return reserve,assets,service

def run():
    counts=Counter(); horizons={}
    for share,r,u,d,recovery,s,y in product([.25,.5,.75],[0,.02,.04],[.02,.04,.08],[.02,.05],[0,.5,1],[0,.2],[5,10,25,50,100]):
        reserve,assets,service=simulate(100,share,r,u,d,recovery,s,y)
        # Joint threshold: preserve initial real reserve and at least 80% of initial physical capacity.
        ok=reserve>=100*share-1e-8 and assets>=100*(1-share)*.8-1e-8
        counts['pass' if ok else 'fail']+=1
        h=horizons.setdefault(y,Counter()); h['pass' if ok else 'fail']+=1
        assert min(reserve,assets,service)>=0
    assert simulate(0,.5,.04,.02,.02,1,0,100)==(0,0,0)
    assert simulate(100,.5,0,.04,.02,1,0,1)==(48,50,50)
    assert simulate(100,.5,.04,.04,.02,1,0,100)==(50,50,5000)
    assert simulate(100,.5,.04,.04,.02,1,.2,100)[1]<50
    return dict(cases=sum(counts.values()),counts=counts,horizons=horizons)
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
