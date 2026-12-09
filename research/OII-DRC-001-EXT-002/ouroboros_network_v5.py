from itertools import product
from collections import defaultdict, Counter
import json
# Five equal-demand communities on a line; synthetic annual budget 100.
# Fixed overhead per hub, mobile transport premium, and capacity cost.
ARCH={'central':([2],0),'distributed':([0,1,2,3,4],0),'mobile':([2],1),'hybrid':([0,2,4],1)}
def coverage(name, overhead, premium, radius, shock, demand):
    sites,mobile=ARCH[name]
    capacity=max(0,100-overhead*len(sites)-premium*mobile)/len(sites)
    # Allocate via maximum flow, with equal service value and reachable demand.
    from collections import deque
    edges=defaultdict(dict)
    def edge(a,b,c):
        edges[a][b]=c; edges[b][a]=0
    for j,p in enumerate(sites):
        edge('s',('h',j),capacity*(0 if shock==p else 1))
        for i in range(5):
            if abs(p-i)<=radius+2*mobile: edge(('h',j),('d',i),1000)
    for i in range(5): edge(('d',i),'t',demand)
    total=0
    while True:
        parent={'s':None}; q=deque(['s'])
        while q and 't' not in parent:
            a=q.popleft()
            for b,c in edges[a].items():
                if c>1e-9 and b not in parent: parent[b]=a;q.append(b)
        if 't' not in parent: break
        b='t'; f=1000
        while parent[b] is not None: a=parent[b];f=min(f,edges[a][b]);b=a
        b='t'
        while parent[b] is not None: a=parent[b];edges[a][b]-=f;edges[b][a]+=f;b=a
        total+=f
    return total/(5*demand)
def run():
    sums=defaultdict(float); wins=Counter(); groups=defaultdict(lambda:defaultdict(float)); n=0
    for o,p,r,s,d in product([2,8,15],[5,15,30],[0,1,2],[-1,0,1,2,3,4],[10,20,30]):
        v={a:coverage(a,o,p,r,s,d) for a in ARCH};n+=1
        for a,x in v.items():
            assert 0<=x<=1+1e-9
            sums[a]+=x;groups['no_outage' if s==-1 else 'outage'][a]+=x
        best=max(v.values()); winners=[a for a,x in v.items() if abs(x-best)<1e-9];wins[winners[0] if len(winners)==1 else 'tie']+=1
    assert coverage('central',2,5,2,2,20)==0
    assert coverage('distributed',2,5,0,2,20)>0
    assert coverage('central',2,5,2,-1,20)==.98
    assert sum(wins.values())==n
    return dict(cases=n,evaluations=n*4,unique_wins=wins,mean={a:round(x/n,6) for a,x in sums.items()},by_outage={g:{a:round(x/(n//6 if g=='no_outage' else n*5//6),6) for a,x in v.items()} for g,v in groups.items()})
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
