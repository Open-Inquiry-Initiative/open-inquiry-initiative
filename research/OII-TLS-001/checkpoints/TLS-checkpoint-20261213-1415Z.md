# OII-TLS-001 checkpoint 016
Observation reference 2026-12-13 14:15 UTC (06:15 PST). Event police record Dec 11 10:47:52 AM, assumed PST, not necessarily onset. Simulation independent 24 hours.
https://roadhazards.nv.gov/ display Dec 13 06:11:09, assumed PST: incident remains listed, possible delays. https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ Dec 12 declaration confirms structural damage. https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html Dec 12 17:30 update attributes partial reopening to NDOT; no full repair verified. https://www.dot.nv.gov/ and https://www.nvroads.com/ inaccessible. https://www.elkocountynv.net/your_services_2/press_releases.php accessible, no fresh statement established. https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS advisory issued 00:57 PST through 10 PST, apparent temperatures forecast -5 to -15 F.
Prior checkpoint 015 commit 36bd1ff059deca948df16392318367fd099e9c87 retrieved. No verified status change. Prior predictions unchanged; TLS-H01 unvalidated, no measured throughput, freight delay, inventories or weather capacity loss. Conceptual OII mapping only.
## Synthetic cumulative backlog exposure
Same 81 matched pairs as 015; compare end-of-hour queue sum, not actual freight delay. Quarter-unit integer arithmetic, no cancellations, 24 hours. 3888 checks passed, 45/81 pairs differ in cumulative exposure, maximum absolute difference 72 normalized demand-hour times hours. Prior endpoint difference 3/81. Selected metric is a new synthetic control, not calibrated.
Reproduction JS:
```js
let n=0,diff=0,max=0;
for(const q0 of [0,20,100])for(const d of [3,4,5])for(const c of [4,5,6])for(const s of [0,1,2]){
let a=[];
for(const late of [false,true]){
let q=q0,area=0;
for(let t=0;t<24;t++){
let cap=c-((late?t>=12:t<12)?s:0),served=Math.min(q+d,cap),next=q+d-served;
if(next<0||next+served!==q+d)throw Error("fail");
q=next;area+=q;n++;
}a.push(area);
}if(a[0]!==a[1])diff++;max=Math.max(max,Math.abs(a[0]-a[1])/4);
}console.log({n,diff,max});
```
Continue strictly non-operational observation; no independent computational reproduction or empirical calibration. Full recovery unverified.