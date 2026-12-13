# OII-TLS-001 checkpoint 018
Observation reference 2026-12-13 16:16:54 UTC / 08:16:54 PST. Police display 08:11:45 AM (assumed PST), event record Dec 11 10:47:52 AM (record time, not necessarily onset): https://roadhazards.nv.gov/ still lists possible delays. Indexed Dec 12 governor declaration corroborates structural damage; direct open failed: https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ . NDOT-attributed Dec 12 17:30 reopening update https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html remains latest established milestone. https://www.dot.nv.gov/ and https://www.nvroads.com/ direct retrieval failed. https://www.elkocountynv.net/your_services_2/press_releases.php retrieved, no fresh statement established. NWS https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS issued 00:57 PST, advisory through 10 PST, apparent temperatures -5 to -15 F forecast. No measured freight/weather impact.
Prior checkpoint 017 commit 8793ced23aa5f0db808900b3dd78dac20c4f1b4e fetched. No verified recovery change. Simulation clock independent 24h; exact quarter-unit integers, no cancellations, constant demand, 12h early/late disturbance. Replay 3888 conservation checks, 45/81 cumulative differences, 3/81 endpoint differences, max cumulative difference 72; additional peak metric differs in 6/81. Reproduction:
```js
let n=0,diff=0,end=0,max=0,peak=0;
for(const q0 of [0,20,100])for(const d of [3,4,5])for(const c of [4,5,6])for(const s of [0,1,2]){
let a=[],e=[],p=[];
for(const late of [false,true]){
let q=q0,area=0,m=q;
for(let t=0;t<24;t++){let cap=c-((late?t>=12:t<12)?s:0),served=Math.min(q+d,cap),next=q+d-served;if(next<0||next+served!==q+d)throw Error("fail");q=next;area+=q;m=Math.max(m,q);n++}
a.push(area);e.push(q);p.push(m)}
if(a[0]!==a[1])diff++;if(e[0]!==e[1])end++;if(p[0]!==p[1])peak++;max=Math.max(max,Math.abs(a[0]-a[1])/4)}
console.log({n,diff,end,max,peak});
```
No calibration, no observed freight throughput, queues, delivery delays or inventories. TLS-H01 remains empirically untested; prior predictions unchanged. Peak metric exploratory, not preregistered. OII mappings conceptual, no framework execution. Connectivity does not establish full recovery. Continue non-operational observation.