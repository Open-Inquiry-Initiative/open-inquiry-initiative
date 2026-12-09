from itertools import product
from collections import defaultdict, Counter
import json
POLICIES=('direct','production','humanitarian','adaptive')
def simulate(policy,cash,virgin,energy,price,shock,years):
    stock=100.; initial=virgin; lost=0.; history=[]
    for t in range(years):
        cash*=1.02; damage=stock*shock if (t+1)%10==0 else 0
        stock-=damage; lost+=damage; e=energy; h=p=0.
        if policy=='production':
            p=min(stock*.2,e/2,cash/.5); cash+=p*(price-.5); e-=2*p
        h=min(stock-p,e,cash/.1); cash-=h*.1; e-=h
        # Humanitarian-first reserves 80 units of service before selling surplus.
        if policy in ('humanitarian','adaptive'):
            # Reallocate only service above the fixed essential floor.
            spare=max(0,h-80)
            if policy=='adaptive':
                spare=spare if price> .5 and cash<2*stock else 0
            p=min(stock*.2,spare,(e+spare)/2,(cash+.1*spare)/.5)
            # Reduce service only as needed to free capacity, energy and cash.
            cut=max(p-(stock-h),2*p-e,(.5*p-cash)/.1,0)
            assert cut<=spare+1e-7
            h-=cut; cash+=.1*cut; e+=cut
            cash+=p*(price-.5); e-=2*p
        retired=stock*.05; stock-=retired
        recycled=min(retired*.8,e/2,cash/.5); cash-=recycled*.5; e-=2*recycled
        new=min(100-stock-recycled,virgin,e/3,cash); cash-=new; e-=3*new; virgin-=new
        stock+=recycled+new; lost+=retired-recycled; history.append(h)
        assert min(stock,cash,virgin,e,h)>=-1e-7
        assert abs(stock+lost-100-(initial-virgin))<1e-7
    return (sum(history)/years,min(history),sum(h<80-1e-8 for h in history)/years,stock,cash)
def run():
    groups=defaultdict(lambda:defaultdict(lambda:[0.]*5)); counts=Counter(); n=0
    for args in product([50,200,1000],[0,50,200],[50,100,150],[.25,1,3],[0,.2],[5,10,25,50,100]):
        v={p:simulate(p,*args) for p in POLICIES}; n+=1
        best=max(x[0] for x in v.values()); winners=[p for p,x in v.items() if abs(x[0]-best)<1e-8]; counts[winners[0] if len(winners)==1 else 'tie']+=1
        for p,x in v.items():
            for i,a in enumerate(x): groups[args[-1]][p][i]+=a
    assert simulate('direct',0,0,0,1,0,5)[0]==0
    assert simulate('adaptive',1000,200,150,.25,0,5)==simulate('direct',1000,200,150,.25,0,5)
    return dict(cases=n,wins=counts,horizons={y:{p:[round(a/(n/5),4) for a in x] for p,x in g.items()} for y,g in groups.items()})
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
