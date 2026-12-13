# OII-TLS-001 checkpoint 024
Observation reference 2026-12-13 22:09 UTC / 14:09 PST (rounded). Prior checkpoint 023 read back at 92f52e3ac6ba3a21c7da03c33ca4c39e742f731c. Police https://roadhazards.nv.gov/ snapshot 13:52:11 PST retains possible delays; event record Dec 11 10:47:52 PST, not exact onset. Incident and county emergency corroborated by https://www.gov.nv.gov/siteassets/content/newsroom/prs/2026/signed-declaration-of-emergency--i-80-carlin-tunnels.pdf and https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ . NDOT https://www.dot.nv.gov/ and Nevada 511 https://www.nvroads.com/ inaccessible. County https://www.elkocountynv.net/your_services_2/press_releases.php retrieved; no fresh recovery evidence established. NWS https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS 09:42 PST bulletin confirms 10:00 expiration. Historical reopening report https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-tunnel-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html ; no full recovery verified. No measured freight throughput, inventory, delays or weather capacity impact; TLS-H01 unvalidated, predictions unchanged. OII mappings conceptual.
Fresh internal implementation reproduced prior reported results: 162 trajectories, 3888 checks, endpoint 3/81, peak 6/81, cumulative 45/81, maximum cumulative difference 72. Quarter-unit arithmetic, 24 simulated hours, no cancellations, no calibration. No third-party reproduction. Continue strictly non-operational observation.
```js
let n=[0,0,0],max=0,checks=0;
for(let q of [0,20,100])for(let d of [3,4,5])for(let c of [4,5,6])for(let s of [0,1,2]){
 let a=[];
 for(let early of [true,false]){
 let b=q,p=q,z=0;
 for(let t=0;t<24;t++){let cap=c-((t<12)===early?s:0),served=Math.min(b+d,cap),next=b+d-served;if(next<0||next+served!==b+d)throw Error("conservation");checks++;b=next;p=Math.max(p,b);z+=b}
 a.push([b,p,z])}
 a[0].forEach((v,i)=>{if(v!==a[1][i])n[i]++});max=Math.max(max,Math.abs(a[0][2]-a[1][2])/4)}
console.log({n,max,checks})
```
