from itertools import product
from collections import Counter
from fractions import Fraction as F
import json

def compare(budget, ratio, inspection, failure, overrun, inventory, years):
    new=100+years
    estimated=100*ratio+2*years
    actual=100*ratio*(1+overrun)+2*years
    baseline=budget//new
    # Screen only if forecast cost is favorable. Failed inspections consume funds.
    attempts=min(inventory, int(budget//(estimated+inspection))) if estimated+inspection<new else 0
    screened=attempts*inspection
    successful=int(attempts*(1-failure))
    acquired=min(successful,int((budget-screened)//actual))
    remaining=budget-screened-acquired*actual
    return baseline, acquired+remaining//new

def run():
    counts=Counter(); by_failure={}; by_overrun={}
    for b,r,i,f,o,n,y in product([0,10,100,1000,10000,100000,1000000,45000000,51000000],map(F,['0.5','0.8','1.2']),[0,5,15],map(F,['0','0.25','0.5']),map(F,['0','0.25','0.75']),[0,100,10000],[5,25,100]):
        a,c=compare(b,r,i,f,o,n,y)
        k='win' if c>a else 'loss' if c<a else 'tie'
        counts[k]+=1
        by_failure.setdefault(str(f),Counter())[k]+=1
        by_overrun.setdefault(str(o),Counter())[k]+=1
    assert compare(0,F(1,2),5,F(0),F(0),100,5)==(0,0)
    assert compare(1000,F(1,2),5,F(0),F(0),0,5)==(9,9)
    assert compare(1000,F(1,2),0,F(0),F(0),100,5)[1]>9
    assert compare(1000,F(1,2),15,F(1,2),F(3,4),100,5)[1]<9
    return dict(cases=sum(counts.values()),counts=counts,by_failure=by_failure,by_overrun=by_overrun)
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
