# PROJECT BOREALIS — OII-BOREALIS-001
Authorized 2026-12-31. Status: analytical baseline only; no hardware validation.
## Question
Can adaptive sealed vapor-compression cooling improve useful computation per wall-plug kWh relative to air and liquid cooling?
## BOR-001–012
Historical precedent; sealed circuits; variable-speed compressors; thermal modeling; dew point; hybrid cooling; thermal storage; predictive control; throughput per watt; lifecycle economics; modular architecture; independent replication.
## BOR-004/009 first pass
Steady-state idealized energy balance: compressor input = Q/COP; condenser rejection = Q + Q/COP. COP is assumed, not measured. Excludes pumps/fans and other system loads.
Load W | COP | compressor W | rejected W
---|---|---|---
150 | 2 | 75.0 | 225.0
150 | 3 | 50.0 | 200.0
150 | 4 | 37.5 | 187.5
330 | 2 | 165.0 | 495.0
330 | 3 | 110.0 | 440.0
330 | 4 | 82.5 | 412.5
600 | 2 | 300.0 | 900.0
600 | 3 | 200.0 | 800.0
600 | 4 | 150.0 | 750.0
1000 | 2 | 500.0 | 1500.0
1000 | 3 | 333.3 | 1333.3
1000 | 4 | 250.0 | 1250.0
At 330 W and COP 3, compressor adds 110 W. If baseline wall power is 400 W and all other loads are unchanged, throughput must improve by more than 27.5% to improve throughput per watt. This is a hypothetical threshold, not a measured hardware result.
## BOR-005
Magnus approximation: gamma=ln(RH/100)+17.62*T/(243.12+T); dew point=243.12*gamma/(17.62-gamma). At 25 C and 60% RH, dew point about 16.7 C. Illustrative 3 C margin gives minimum exposed surface target 19.7 C. Sensor uncertainty and local cold spots require validation; fail safe to passive cooling.
## Next gates
Compare air, AIO, passive two-phase and hybrid chiller under matched workloads and ambient conditions. Measure wall power, throughput, temperatures, noise, transient behavior and failures. No refrigerant handling or hardware changes authorized in this phase. Historical claims require primary-source verification. Publish negative results. No novelty or efficiency claim established.
