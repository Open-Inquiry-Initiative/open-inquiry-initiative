"""Deterministic control for the five-arm study and blinded scorer."""
import hashlib
import json
import random
from pathlib import Path
from time import perf_counter, process_time

from ledger import Ledger, encode
from scale import HUMAN, KEY, event

def tasks(seeds, count):
    for seed in seeds:
        rng = random.Random(seed)
        for i in range(count):
            multiplier = rng.randrange(1, 97)
            target = rng.randrange(97)
            feature = (target + rng.randrange(-4, 5)) % 97
            yield f"{seed}:{i}", multiplier, target, feature

def proposals(task, history, budget):
    uid, multiplier, _, feature = task
    random_directions = random.Random(uid).sample(range(97), budget)
    human_rule = [(feature + delta) % 97 for delta in range(budget)]
    hybrid = [item for pair in zip(human_rule, random_directions) for item in pair][:budget]
    historical = [x for x in dict.fromkeys(hybrid + list(range(97))) if x not in history][:budget]
    relationships = sorted(range(97), key=lambda x: min(
        (x * multiplier - feature) % 97, (feature - x * multiplier) % 97))
    advisory = [x for x in relationships if x not in history][:budget]
    return human_rule, random_directions, hybrid, historical, advisory

def score(transcript, oracle, history):
    hits = [candidate for candidate in transcript if oracle(candidate)]
    return dict(accuracy=len(hits)/len(transcript),
                novelty=sum(c not in history for c in transcript)/len(transcript),
                duplicates=len(transcript)-len(set(transcript)),
                known_repeats=sum(c in history for c in transcript),
                new_discoveries=len({x for x in hits if x not in history}))

def run():
    config = json.loads(Path(__file__).with_name("protocol.json").read_text(encoding="utf-8-sig"))
    budget = config["oracle_calls_per_task"]
    names = ("human-rule", "machine-random", "hybrid-rule", "hybrid-history", "hybrid-relationship")
    labels = {}
    work = []
    ledger = Ledger(":memory:", KEY)
    for task in tasks(config["development_seeds"], config["tasks_per_seed"]):
        uid, multiplier, target, _ = task
        known = target * pow(multiplier, -1, 97) % 97
        ledger.append(HUMAN, [event(uid, text=str(known))])
    history = {int(row["text"]) for row in ledger.page(None, ledger.verify()[0])}
    ledger.db.close()
    for task in tasks(config["held_out_seeds"], config["tasks_per_seed"]):
        uid, multiplier, target, feature = task
        # Generators receive the feature and multiplier only.
        directions = proposals((uid, multiplier, None, feature), history, budget)
        for name, candidates in zip(names, directions, strict=True):
            opaque = hashlib.sha256(encode([uid,name]).encode()).hexdigest()[:20]
            labels[opaque] = name
            work.append((opaque, uid, multiplier, target, candidates))
    random.Random(309).shuffle(work)
    raw = []
    for opaque, uid, multiplier, target, candidates in work:
        assert len(candidates) == budget
        oracle = lambda x: (x * multiplier) % 97 == target
        start, cpu = perf_counter(), process_time()
        scores = score(candidates, oracle, history)
        duration, cpu_cost = perf_counter()-start, process_time()-cpu
        raw.append(dict(id=opaque, task=uid, candidates=candidates, scores=scores,
                        oracle_calls=budget, score_wall_s=duration, score_cpu_s=cpu_cost))
    summary = {}
    for name in names:
        arm = [row for row in raw if labels[row["id"]] == name]
        calls = sum(row["oracle_calls"] for row in arm)
        stats = {metric: sum(row["scores"][metric] for row in arm)
                 for metric in arm[0]["scores"]}
        for metric in ("accuracy", "novelty"):
            stats[metric] /= len(arm)
        summary[name] = dict(stats, oracle_calls=calls,
                             discoveries_per_1000_calls=1000*stats["new_discoveries"]/calls,
                             score_wall_s=sum(row["score_wall_s"] for row in arm),
                             score_cpu_s=sum(row["score_cpu_s"] for row in arm))
    fingerprint = hashlib.sha256(encode([
        {k:v for k,v in row.items() if k not in {"score_wall_s","score_cpu_s"}} for row in raw
    ]).encode()).hexdigest()
    return dict(config=config, history=sorted(history), label_key=labels, summary=summary,
                fingerprint=fingerprint, raw=raw)

if __name__ == "__main__":
    first, second = run(), run()
    assert first["fingerprint"] == second["fingerprint"]
    first["same_process_replay_agrees"] = True
    print(json.dumps(first, indent=2))
