from itertools import product
from collections import Counter, defaultdict
import json

def simulate(policy, cash, virgin, energy, price, shock, years):
    stock=100.; lost=0.; initial_virgin=virgin; service=0.
    for t in range(years):
        cash*=1.02
        damage=stock*shock if (t+1)%10==0 else 0
        stock-=damage; lost+=damage
        e=energy
        # Production sells a labor/service output, not material goods.
        # External buyers and labor availability are assumed.
        p=min(stock*policy,e/2,cash/.5)
        cash+=p*(price-.5); e-=2*p
        h=min(stock-p,e,cash/.1)
        cash-=.1*h; e-=h; service+=h
        retired=stock*.05; stock-=retired
        recycled=min(retired*.8,e/2,cash/.5)
        cash-=recycled*.5; e-=2*recycled
        new=min(100-stock-recycled,virgin,e/3,cash)
        cash-=new; e-=3*new; virgin-=new
        stock+=recycled+new; lost+=retired-recycled
        assert min(stock,cash,virgin,e,h)>=-1e-7
        assert abs(stock+lost-100-(initial_virgin-virgin))<1e-7
    return service/years,stock,cash,virgin

def run():
    counts=Counter(); groups=defaultdict(lambda:[0.,0.,0]); n=0
    for args in product([50,200,1000],[0,50,200],[50,100,150],[.25,1,3],[0,.2],[5,10,25,50,100]):
        a=simulate(0,*args); b=simulate(.2,*args); n+=1
        counts['win' if b[0]>a[0]+1e-8 else 'loss' if b[0]<a[0]-1e-8 else 'tie']+=1
        g=groups[args[-1]]; g[0]+=a[0];g[1]+=b[0];g[2]+=1
    assert simulate(0,0,0,0,1,0,5)[0]==0
    assert simulate(.2,0,0,0,1,0,5)[0]==0
    assert simulate(.2,1000,200,150,.25,0,5)[0]<simulate(0,1000,200,150,.25,0,5)[0]
    return dict(cases=n,counts=counts,horizons={k:[round(v[0]/v[2],4),round(v[1]/v[2],4)] for k,v in groups.items()})
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
