# OII-TLS-001 checkpoint 014
Observation start 2026-12-13 12:13 UTC (04:13 PST). Event police record Dec 11 10:47:52 PST, not necessarily onset. Simulation independent 24 hours.
## Evidence
https://roadhazards.nv.gov/ — fresh display Dec 13 04:09:16 PST, incident still listed with possible delays; access restored since 013. Not a capacity measurement.
https://www.gov.nv.gov/press-releases/governor-lombardo-declares-state-of-emergency-in-elko-county-following-partial-collapse-of-carlin-tunnel/ — Dec 12 declaration corroborates incident and structural damage.
https://www.2news.com/news/local/both-directions-of-i-80-reopen-near-carlin-governor-lombardo-declares-state-of-emergency/article_1699c5fa-df15-427d-ac59-b6c267f8473b.html — Dec 12 17:30 PST attributed reopening, not full repair.
https://www.nvroads.com/ and https://www.dot.nv.gov/ inaccessible; https://www.elkocountynv.net/your_services_2/press_releases.php no matching text.
https://forecast.weather.gov/product.php?issuedby=LKN&product=NPW&site=NWS — Dec 13 00:57 PST advisory through 10 PST, forecast apparent temperatures -5 to -15 F, unchanged.
## Executed sensitivity
Prior checkpoint 013 fetched at df3b1c1e2f887a60f5c4bec21136436fc6cd9c54. Python Fraction arithmetic, 81 scenarios, 1944 hourly compound conservation/nonnegative checks passed. No cancellations. Reproduction in quarter units:
```python
for q0 in (0,20,100):
 for d in (3,4,5):
  for c in (4,5,6):
   for shock in (0,1,2):
    q=q0
    for t in range(24):
     cap=c-(shock if t<12 else 0)
     served=min(q+d,cap)
     new=q+d-served
     assert new>=0 and new+served==q+d
     q=new
    print(q0/4,d/4,c/4,shock/4,q/4)
```
At D=.75 C=1, endpoints for shocks 0,.25,.50 are [0,0,0] for Q0=0, [0,2,5] for Q0=5, [19,22,25] for Q0=25. Prior linear result reproduced at Q0=25 but not universal at queue floor. Initial backlogs selected as synthetic controls. No empirical calibration or independent reproduction. Freight delays, throughput, inventories and weather effects unknown; TLS-H01 remains unvalidated. No previous predictions changed. OII integrations conceptual. No new recovery milestone; continue strictly non-operational observation.