# CHRONOS cycle 003 — biological transfer
Sources: https://pubmed.ncbi.nlm.nih.gov/18237257/ ; https://doi.org/10.1111/j.1945-5100.2011.01184.x ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9298492/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC3870607/
Horneck 2008 reports organism-specific survival under simulated launch shocks, roughly 5–40 GPa for spores and lichens, 5–10 GPa for cyanobacteria. Meyer 2011 identifies dependence on host rock, temperature and pressure. Neither demonstrates historical biological transfer. Worth 2013 models rock exchange, not observed viable extraterrestrial organisms.
Executed synthetic sensitivity: five conditional gates (ejection, shock survival, transit survival, entry survival, establishment), each assigned identical hypothetical conditional probability p. q=p^5. N independent hypothetical opportunities; probability at least one success = -expm1(N*log1p(-q)). No empirical probability estimates; independence across opportunities is unvalidated; source life assumed. Results:
[
  {
    "p": 0.1,
    "n": 1000,
    "q": 0.000010000000000000003,
    "atLeastOne": 0.009950215753652418
  },
  {
    "p": 0.1,
    "n": 1000000,
    "q": 0.000010000000000000003,
    "atLeastOne": 0.9999546023401924
  },
  {
    "p": 0.1,
    "n": 1000000000,
    "q": 0.000010000000000000003,
    "atLeastOne": 1
  },
  {
    "p": 0.01,
    "n": 1000,
    "q": 1.0000000000000002e-10,
    "atLeastOne": 9.999999500500018e-8
  },
  {
    "p": 0.01,
    "n": 1000000,
    "q": 1.0000000000000002e-10,
    "atLeastOne": 0.00009999500017166202
  },
  {
    "p": 0.01,
    "n": 1000000000,
    "q": 1.0000000000000002e-10,
    "atLeastOne": 0.09516258196856463
  },
  {
    "p": 0.001,
    "n": 1000,
    "q": 1e-15,
    "atLeastOne": 9.999999999995006e-13
  },
  {
    "p": 0.001,
    "n": 1000000,
    "q": 1e-15,
    "atLeastOne": 9.999999995000006e-10
  },
  {
    "p": 0.001,
    "n": 1000000000,
    "q": 1e-15,
    "atLeastOne": 9.999995000001673e-7
  }
]
Reproduction: for p in (0.1,0.01,0.001): for each N in (1000,1000000,1000000000) compute formula above. Controls q=0 implies zero; q=1 implies one for N>=1. Monotonicity in p and N checked by inspection. No historical inference. CHR-005 preliminary literature and synthetic sensitivity complete; CHR-006 requires origin-discriminating observations. No biological experiments or tower execution.