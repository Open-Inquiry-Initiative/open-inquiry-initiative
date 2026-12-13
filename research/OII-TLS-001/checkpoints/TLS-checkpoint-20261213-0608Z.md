# OII-TLS-001 checkpoint 008
Observation clock: 2026-12-13 06:08 UTC (Dec 12 22:08 PST), approximate checkpoint start. Event clock: police record Dec 11 10:47:52 PST, not necessarily crash onset. Simulation clock: independent 72 recovery hours.

## Evidence
- https://roadhazards.nv.gov/ — Dec 12 22:02:01 PST display, original Carlin incident still listed with possible delays. Compared with checkpoint 007 local report (21:01:56 PST snapshot), no substantive change.
- https://www.nvroads.com/ and https://www.dot.nv.gov/ — direct retrieval failed.
- https://www.elkocountynv.net/your_services_2/press_releases.php — accessible, no Carlin match.
- https://www.2news.com/news/local/gov-lombardo-declares-state-of-emergency-after-carlin-tunnel-crash-westbound-80-reopens/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html — Dec 12 17:30 PST update attributes restored corridor connectivity to NDOT; full repairs pending. Exact reopening time remains unresolved as noted in checkpoint 007. No new verified recovery milestone.
- https://beta.weather.gov/forecast/county/32007/ — NWS advisory effective Dec 12 19:00 to Dec 13 10:00 PST, apparent temperatures forecast -5 to -15 F. Forecast, not measured impact.

## Executed synthetic experiment
Initial backlog 25 normalized demand-hours, constant arrivals D and capacity C, no cancellations. Python Fraction, 72 hourly steps per scenario: served=min(Q+D,C); next=Q+D-served; assert Q+D==served+next and next>=0; Q=next. Assert endpoint Q==max(0,25+72*(D-C)). D rows 0.75,1,1.25; C columns 1,1.25,1.5. Residuals [7,0,0], [25,7,0], [43,25,7]. 648 hourly compound checks and 9 endpoint checks passed. Horizon selected to extend checkpoint 007's 48 hours; not elapsed incident time or a forecast.

No measured freight throughput, delays, backlog or inventory; no empirical calibration or predictive validation. TLS-H01 remains unvalidated; prior predictions unchanged. Checkpoint 006 commit independently retrieved (b07966b855255289f1ad51d56db6ec49adbcd576). OII framework mappings conceptual only. Full recovery unverified; continue observation. Strictly non-operational independent research.
