from itertools import product
from collections import Counter
import json
# Synthetic lifecycle costs per equivalent unit, thousands of dollars.
# Eligibility is share of delivered units, not share of budget.
def capacity(budget,new,reuse,share,maintenance_new,maintenance_reuse,years):
    a=new+years*maintenance_new
    b=reuse+years*maintenance_reuse
    return int(budget//a),int(budget//((1-share)*a+share*b))
def run():
    counts=Counter(); total=0
    for budget,new,ratio,share,mn,mr,years in product([1000,10000,100000,45000000,51000000],[80,100,150],[.5,.8,1,1.2,1.5],[0,.25,.5,.75,1],[1,2],[1,2,4],[5,10,25,50,100]):
        a,b=capacity(budget,new,new*ratio,share,mn,mr,years)
        counts['reuse_wins' if b>a else 'new_wins' if a>b else 'tie']+=1; total+=1
    assert sum(counts.values())==total
    assert capacity(100000,100,65,0,1,4,25)[0]==capacity(100000,100,65,0,1,4,25)[1]
    assert capacity(100000,100,65,.6,1,4,5)[1]>capacity(100000,100,65,.6,1,4,5)[0]
    assert capacity(100000,100,65,.6,1,4,25)[1]<capacity(100000,100,65,.6,1,4,25)[0]
    return {'cases':total,**counts,'example_5y':capacity(100000,100,65,.6,1,4,5),'example_25y':capacity(100000,100,65,.6,1,4,25)}
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
