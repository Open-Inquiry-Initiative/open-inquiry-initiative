from itertools import product
from collections import Counter, defaultdict
import json

def simulate(circular, reserve, rate, energy, virgin_cap, recovery, shock, years):
    stock=100.; cash=reserve; virgin=lost=service=0.
    for t in range(1,years+1):
        cash*=1+rate
        damage=stock*shock if t%10==0 else 0
        stock-=damage; lost+=damage
        operating=min(cash,stock*.02); cash-=operating
        service+=min(stock,operating/.02)
        retired=stock*.1; stock-=retired
        recycled=min(retired*recovery,energy/2,cash/.5) if circular else 0
        cash-=recycled*.5
        new=min(100-stock-recycled,virgin_cap,max(0,energy-2*recycled)/3,cash)
        cash-=new; virgin+=new; lost+=retired-recycled
        stock+=recycled+new
        assert abs(stock+lost-100-virgin)<1e-7
        assert min(stock,cash,new)>=-1e-8 and stock<=100+1e-8
        assert 2*recycled+3*new<=energy+1e-8
    return stock,cash,service/years,virgin

def run():
    counts=Counter(); groups=defaultdict(lambda:[0.,0.,0.,0.,0]); n=0
    for args in product([100,500,2000],[0,.04],[5,20,40],[0,5,15],[.5,.9],[0,.2],[5,10,25,50,100]):
        a=simulate(False,*args); b=simulate(True,*args); n+=1
        counts['win' if b[2]>a[2]+1e-8 else 'loss' if b[2]<a[2]-1e-8 else 'tie']+=1
        g=groups[args[-1]]
        for i,v in enumerate([a[2],b[2],a[0],b[0]]):g[i]+=v
        g[4]+=1
    assert simulate(False,0,0,0,0,.9,0,5)[1]==0
    assert simulate(True,500,0,0,0,.9,0,5)==simulate(False,500,0,0,0,.9,0,5)
    return dict(cases=n,counts=counts,horizons={k:[round(x/v[4],4) for x in v[:4]] for k,v in groups.items()})
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
