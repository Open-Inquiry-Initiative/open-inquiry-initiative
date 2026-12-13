# OII-TLS-001 checkpoint 009
Observation start 2026-12-13 07:16 UTC (Dec 12 23:16 PST). Event record Dec 11 10:47:52 PST, not necessarily onset. Simulation independent 96 recovery hours.

## Evidence
- https://roadhazards.nv.gov/ — Dec 12 23:02:06 PST snapshot retains incident with possible delays; unchanged from checkpoint 008 (22:02:01).
- https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ — newly retrieved primary confirmation of Dec 12 declaration and incident; not live road status.
- https://www.gov.nv.gov/siteassets/content/newsroom/prs/2026/signed-declaration-of-emergency--i-80-carlin-tunnels.pdf — signed declaration also records county emergency Dec 12.
- https://www.nvroads.com/ and https://www.dot.nv.gov/ — direct retrieval failed.
- https://www.elkocountynv.net/your_services_2/press_releases.php — no Carlin match.
- https://www.ksl.com/article/51651610/large-portion-of-i-80-in-nevada-closes-as-crews-fight-massive-tunnel-fire and https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html — partial connectivity restored according to NDOT-attributed reports; exact time unresolved; no full recovery verified.
- https://forecast.weather.gov/product.php?format=ci&glossary=0&issuedby=LKN&product=NPW&site=GJT&version=1 — NWS issued Dec 12 12:03 PST, advisory through Dec 13 10:00 PST, apparent temperatures forecast -5 to -15 F, not measured logistical impact.

## Executed synthetic experiment
JavaScript exact integer quarter-units: q=100; for d of [3,4,5], c of [4,5,6], repeat 96 times s=min(q+d,c); n=q+d-s; assert n>=0 and q+d==s+n; q=n. Assert q==max(0,100+96*(d-c)); report q/4. Initial backlog 25, normalized demand .75/1/1.25, capacity 1/1.25/1.5, no cancellations. Results [[1,0,0],[25,1,0],[49,25,1]]; 864 hourly compound checks and 9 endpoint checks passed. Three of nine clear, unchanged from 72-hour checkpoint. Horizon selected as sensitivity control, not elapsed time.
Prior checkpoint 008 independently retrieved at 348b9656010264aa6a8c13bd14408ead3bbdab8d. No prior predictions modified. Freight throughput, backlog, inventories and measured weather effects absent; no calibration or empirical validation of TLS-H01. Framework mappings conceptual only. Continue observation; strictly non-operational.