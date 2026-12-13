# OII-TLS-001 checkpoint 015
Observation start 2026-12-13 13:11:40 UTC (05:11:40 PST). Event police record Dec 11 10:47:52 PST, not necessarily onset. Simulation independent 24 hours.
## Evidence
https://roadhazards.nv.gov/ — display Dec 13 05:09:30, assumed PST, incident still listed with possible delays; no change from 014. Not a capacity measurement.
https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ — Dec 12 declaration corroborates structural damage.
https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html — Dec 12 17:30 PST attributed reopening, not full repair.
https://www.nvroads.com/ and https://www.dot.nv.gov/ inaccessible; https://www.elkocountynv.net/your_services_2/press_releases.php accessible but no fresh statement established.
https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS — Dec 13 00:57 PST advisory through 10 PST, apparent temperatures forecast -5 to -15 F.
## Executed sensitivity
Prior checkpoint 014 fetched at 982319e08346ac3a2dc4c372bf501e6d1bc3fc25. Exact integer JavaScript arithmetic in quarter units, 81 matched pairs, 162 trajectories, 3888 conservation/nonnegative checks passed. No cancellations. Reproduction:
```js
for(const q0 of [0,20,100])for(const d of [3,4,5])for(const c of [4,5,6])for(const s of [0,1,2]){
 let ends=[];
 for(const late of [false,true]){
 let q=q0;
 for(let t=0;t<24;t++){
 let cap=c-((late?t>=12:t<12)?s:0), served=Math.min(q+d,cap), next=q+d-served;
 if(next<0||next+served!==q+d)throw Error("fail");
 q=next;
 }ends.push(q/4);
 }console.log(q0/4,d/4,c/4,s/4,ends);
}
```
3/81 pairs differ in final backlog despite identical total nominal capacity. At Q0=0,D=.75,C=1, shock=.5, early endpoint 0 versus late endpoint 3. Timing chosen as synthetic control; queue floor prevents banking unused capacity. No empirical calibration, independent reproduction or actual OII framework execution. Freight throughput, delays, inventories and weather effects unknown; TLS-H01 unvalidated, prior predictions unchanged. No new recovery milestone; continue non-operational observation.