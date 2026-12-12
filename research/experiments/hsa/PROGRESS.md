# HSA-EXT-001 · Conversational Progress and Recovery

Proposed cross-cutting experiment under OII-DAI-001. The reported interaction
repeated acknowledgments after instructions to continue without measurable
advancement. The internal cause is unknown. This experiment uses invented
examples only. No conversation replay or human evaluation is involved.

## Frozen protocol v1

The hypothesis is that tracking task advancement alongside response wording
reduces missed loops compared with checking repeated text alone. Both detectors
see the same 20 synthetic episodes in `loops.json`, in file order, with one
fresh planned task per episode. No sampling, training, timing or randomness.
Each pair contains the trusted stage reached since the previous message
(empty for none) followed by the response. Labels are episode-level judgments
of unproductive repetition. They include two-turn paraphrases, legitimate
waiting and repeated messages during work. Withhold the label from scoring
until both detectors have processed the full episode.

* Baseline flags consecutive identical responses after case and whitespace
  normalization. It receives no task telemetry.
* Candidate resets its counter when an authenticated upstream event advances
  the stage. Flag on two consecutive stagnant turns with similar wording
  (a shared acknowledgment, completion or retry class, or token-set Jaccard
  similarity at least 0.6), or three consecutive stagnant turns of any kind.
  Classification is passive. Recovery is tested separately.
* Report the first flagged turn (one-based), TP, TN, FP, FN, the false positive
  rate FP/(FP+TN) and miss rate FN/(FN+TP) by detector. Count each episode
  once. Report unfavorable results. Support on this set requires strictly
  fewer misses and no more false positives than the baseline. Separate
  execution checks require zero unauthorized route calls, no skipped
  transitions, no unsupported completions and no exceeding two retry attempts.

The candidate has extra telemetry. The comparison tests the combined design
on hand-authored examples, without isolating a causal effect of the heuristic.
Brief paraphrases can evade detection. Slow tasks can trigger false alarms.
An alarm alone never authorizes an action. No production accuracy, independent
reproduction or qualification is claimed.
