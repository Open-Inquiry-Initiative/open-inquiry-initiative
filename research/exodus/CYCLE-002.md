# Cycle 002
Executed exploratory four-class synthetic likelihood model in sandbox: 160000 trials, 20 configurations, 8000 each. CPU 0.505549529 s; minimum sampled host available RAM 0.7981809476961714. Separate seeds 20261231+row*100+truth; 12 records; diagnostic accuracy .95; corruption uniform replacement at 0 or .2; known likelihood, equal priors, posterior threshold .99. Independent/correlated survival 0,.01,.1,.5,1.
Correct/wrong/abstain triples in survival order:
Independent c=0: 0/0/8000;37/0/7963;2480/1/5519;7861/0/139;8000/0/0.
Independent c=.2: 0/0/8000;0/0/8000;569/1/7430;6834/5/1161;7978/1/21.
Correlated c=0: 0/0/8000;100/0/7900;796/0/7204;3943/0/4057;8000/0/0.
Correlated c=.2: 0/0/8000;71/0/7929;777/0/7223;3979/0/4021;7977/1/22.
Total wrong 9. No-evidence controls abstain. Observed monotonic correct counts within each group. HOLD: exploratory only; acceptance criteria not frozen before execution, no real planetary calibration, four classes are abstract symmetric labels, corruption is not full provenance modeling, no independent replication. Do not advance dependent gates. Source remains local sandbox; this commit records results only.
