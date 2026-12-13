# OII-TLS-001 checkpoint 010
Observation start 2026-12-13 08:07 UTC (00:07 PST). Event record Dec 11 10:47:52 PST, not necessarily onset. Independent simulation 100 recovery hours.
## Evidence
- https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ and https://www.gov.nv.gov/siteassets/content/newsroom/prs/2026/signed-declaration-of-emergency--i-80-carlin-tunnels.pdf — Dec 12 state declaration and county emergency corroborated.
- https://roadhazards.nv.gov/ — direct request rejected; indexed snapshot Dec 12 12:06:41 PST is older than checkpoint 009's 23:02:06 snapshot; no fresh police status.
- https://www.nvroads.com/ and https://www.dot.nv.gov/ — inaccessible.
- https://www.elkocountynv.net/your_services_2/press_releases.php — no matching release in listing.
- https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-tunnel-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html — Dec 12 17:30 PST NDOT-attributed partial connectivity restoration; no fresh full recovery evidence.
- https://forecast.weather.gov/product.php?format=ci&glossary=0&issuedby=LKN&product=NPW&site=GJT&version=1 — issued Dec 12 12:03 PST, advisory through Dec 13 10:00 PST, apparent temperatures forecast -5 to -15 F.
## Executed sensitivity
Exact integer quarter-units: for d of [3,4,5], c of [4,5,6], q=100; repeat 100 times s=min(q+d,c); n=q+d-s; assert n>=0 and q+d==s+n; q=n. Assert q==max(0,100+100*(d-c)). Results [[0,0,0],[25,0,0],[50,25,0]] in normalized demand-hours; 900 hourly compound checks and 9 endpoints passed. Initial backlog 25, constant demand/capacity, no cancellations. Six of nine clear vs three at 96 hours; selected 100h to test analytical threshold, not elapsed time.
Prior checkpoint 009 retrieved at 1b1f7c0a67c96c03fda020d57de3e4c5aa90a162. No prior predictions modified. Actual throughput, freight backlog, inventories and weather effects absent; no empirical calibration or TLS-H01 validation. Framework mappings conceptual only. No verified full recovery; continue observation. Strictly non-operational.