from itertools import product
from collections import defaultdict
from fractions import Fraction as F
import json

def simulate(recovery, repair, energy, years):
    stock=F(100); virgin=F(0); lost=F(0); used=F(0)
    for _ in range(years):
        retired=stock*F(1,10)*(1-repair)
        recycled=min(retired*recovery,energy/F(2))
        new=retired-recycled
        virgin+=new; lost+=retired-recycled; used+=2*recycled+3*new
        stock=stock-retired+recycled+new
        assert stock==100 and virgin==lost
    return virgin,used

def run():
    groups=defaultdict(list)
    for r,p,e,y in product(map(F,['0','.5','.9','1']),map(F,['0','.25','.5']),[0,5,20],[5,10,25,50,100]):
        v,u=simulate(r,p,e,y); groups[y].append((v,u))
    assert simulate(F(0),F(0),20,100)==(1000,3000)
    assert simulate(F(1),F(0),20,100)==(0,2000)
    assert simulate(F(1),F(0),0,100)==(1000,3000)
    assert simulate(F('.9'),F('.5'),20,100)==(50,1050)
    return {'cases':sum(map(len,groups.values())), 'horizons':{y:{'mean_virgin':float(sum(v for v,u in g)/len(g)), 'mean_energy':float(sum(u for v,u in g)/len(g))} for y,g in groups.items()},'example_100y':{str(r):list(map(float,simulate(r,F(0),20,100))) for r in map(F,['0','.5','.9','1'])}}
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
