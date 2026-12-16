import numpy as np,json,time
from pathlib import Path
# Frozen policy: maximize expected utility on training families subject to score budget.
# Reanalysis of GEO-007, not fresh independent validation.
p=Path(__file__).parent; d=json.loads((p/'rsi_geo007_results.json').read_text()); rows=d['rows']; policies=list(rows[0]); out=[]; t=time.process_time()
for budget in [0,256,1048576]:
 for penalty in [1,4,20]:
  def agg(rs,policy):
   return {k:sum(r[policy][k] for r in rs) for k in rs[0][policy]}
  def utility(r):return r['accepted']-(penalty+1)*r['wrong_accepted']
  eligible=[k for k in policies if max(r[k]['selection_scores'] for r in rows[:12])<=budget]
  chosen=max(eligible,key=lambda k:utility(agg(rows[:12],k)))
  held=agg(rows[12:],chosen); base=agg(rows[12:],'random'); out.append(dict(budget=budget,penalty=penalty,chosen=chosen,held=held,utility=utility(held),random_utility=utility(base),budget_pass=all(r[chosen]['selection_scores']<=budget for r in rows[12:])))
r=dict(source='GEO-007 retrospective',training_families=12,heldout_families=24,results=out,cpu_seconds=time.process_time()-t); (p/'rsi_geo008_results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
