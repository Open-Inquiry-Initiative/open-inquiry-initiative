from itertools import product
from fractions import Fraction as F
from collections import Counter
import json

def access(capacity, uptime, affordability, geographic, shock):
    return min(F(1),capacity*uptime*(1-shock))*affordability*geographic

def run():
    counts=Counter(); totals=Counter(); n=0
    for c,u,a,g,s in product(map(F,['0.5','1','1.5']),map(F,['0.5','0.8','1']),map(F,['0.4','0.7','1']),map(F,['0.4','0.7','1']),map(F,['0','0.2','0.5'])):
        x=access(c,u,a,g,s); n+=1
        if c>=1:
            counts['nominally_sufficient']+=1
            if x<F('0.8'): counts['sufficient_but_below_80pct']+=1
        counts['below_50pct']+=int(x<F('0.5'))
        counts['at_least_80pct']+=int(x>=F('0.8'))
        totals[str(s)]+=x
    assert access(1,1,1,1,0)==1
    assert access(2,1,0,1,0)==0
    assert access(2,1,1,1,0)==1
    assert access(1,F('.8'),F('.7'),F('.7'),F('.2'))==F('.3136')
    assert access(1,1,1,1,F('.5'))==F('.5')
    return dict(cases=n,counts=counts,mean_by_shock={k:float(v/81) for k,v in totals.items()})
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
