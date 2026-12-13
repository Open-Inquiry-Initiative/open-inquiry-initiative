# OII-TLS-001 checkpoint 017
Observation reference 2026-12-13 15:08 UTC (07:08 PST). Police event record Dec 11 10:47:52 AM, assumed PST, not necessarily onset. Police display Dec 13 06:41:14 AM assumed PST, retrieved this run: https://roadhazards.nv.gov/ continues to list incident with possible delays; snapshot is 27 minutes older than observation reference, not live confirmation. Dec 12 primary declaration confirms structural damage: https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ . Dec 12 17:30 media update attributes partial reopening to NDOT: https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html . No full recovery established. https://www.dot.nv.gov/ and https://www.nvroads.com/ inaccessible. https://www.elkocountynv.net/your_services_2/press_releases.php accessible, no fresh statement established. https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS advisory issued 00:57 PST through 10 PST, forecast apparent temperatures -5 to -15 F. No measured weather impact.
Prior checkpoint 016 commit d7e7e9695f51dad40716030aff53fb542f6c88b8 retrieved. No verified recovery change. Replay rather than expand saturated synthetic experiment. Independent simulation clock 24 hours, no calibration. Quarter-unit integers, constant demand, no cancellations, early/late 12-hour shock. Executed 3888 conservation checks; 45/81 exposure differences, 3/81 endpoint differences, max exposure difference 72 normalized demand-hour times hours. Reproduction:
```js
let n=0,diff=0,end=0,max=0;
for(const q0 of [0,20,100])for(const d of [3,4,5])for(const c of [4,5,6])for(const s of [0,1,2]){
let a=[],e=[];
for(const late of [false,true]){
let q=q0,area=0;
for(let t=0;t<24;t++){
let cap=c-((late?t>=12:t<12)?s:0),served=Math.min(q+d,cap),next=q+d-served;
if(next<0||next+served!==q+d)throw Error("fail");
q=next;area+=q;n++;
}a.push(area);e.push(q);
}if(a[0]!==a[1])diff++;if(e[0]!==e[1])end++;max=Math.max(max,Math.abs(a[0]-a[1])/4);
}console.log({n,diff,end,max});
```
Replay agrees with prior report, not independent third-party reproduction. No observed throughput, freight delays, inventory or queue data; TLS-H01 remains untested empirically, no retrospective forecast changes. Connectivity restoration does not establish normal freight flow. Cold may compound disruption but effect unquantified. OII mapping conceptual; no framework execution. Continue strictly non-operational observation.