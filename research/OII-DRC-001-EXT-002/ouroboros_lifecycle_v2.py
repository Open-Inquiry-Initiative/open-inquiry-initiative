from itertools import product
from collections import Counter
from math import floor
import json

def cost(cap,maint,life,horizon,rate):
    return sum(cap/(1+rate)**t for t in range(0,horizon,life))+sum(maint/(1+rate)**t for t in range(1,horizon+1))

def compare(budget, a,b, inventory,quality):
    new=floor(budget/a)
    # Optimize equivalent service capacity, including the option to avoid reuse.
    k=min(inventory,floor(budget/b)) if quality/b>a**-1 else 0
    mixed=k*quality+floor(max(0,budget-k*b)/a)
    return new,max(new,mixed)

def run():
    counts=Counter()
    for budget,ratio,life,rate,horizon,inventory,q,m in product([0,10,100,1000,10000,100000,1000000,45000000,51000000],[.5,.8,1,1.2],[10,25,50],[0,.03,.06],[5,10,25,50,100],[0,100,10000],[.7,1],[1,4]):
        a=cost(100,1,50,horizon,rate); b=cost(100*ratio,m,life,horizon,rate)
        n,x=compare(budget,a,b,inventory,q)
        counts['adaptive_wins' if x>n+1e-8 else 'tie']+=1
    assert compare(0,100,50,100,1)==(0,0)
    assert compare(1000,100,50,0,1)==(10,10)
    assert compare(1000,100,150,100,1)==(10,10)
    assert compare(1000,100,50,100,1)==(10,20)
    assert cost(100,1,50,5,0)==105
    return dict(cases=sum(counts.values()),**counts)
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
