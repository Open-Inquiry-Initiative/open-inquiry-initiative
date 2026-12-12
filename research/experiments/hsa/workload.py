"""Bounded synthetic recall, context pressure and routing. No remote endpoints."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns
import math
from threading import Lock
import tracemalloc

from ghost import Ghost
from providers import route

SEED = 60208
ARMS = ("unaided", "stateless", "disabled", "persistent")
FAULTS = ("none", "network", "malformed", "impersonation")


def distribution(values):
    if not values:
        return None
    ordered = sorted(values)
    return {"n": len(values), "median_ns": median(values),
            "p95_ns": ordered[math.ceil(.95 * len(values)) - 1],
            "p99_ns": ordered[math.ceil(.99 * len(values)) - 1], "max_ns": ordered[-1]}


def _run(path):
    rng = Random(SEED)
    history = {f"k{i:03}": f"sample-{rng.getrandbits(48):012x}" for i in range(256)}
    tasks = rng.sample(list(history), 64)
    with closing(Ghost.create(path, "fixture", "fixture-1")) as ghost:
        for key, value in history.items():
            ghost.grant("project", key)
            ghost.put("project", key, value, source="fixture", expected=0)

    queued_count = 0
    guard = Lock()

    def lookup(job):
        nonlocal queued_count
        arm, i, queued, depth = job
        key = tasks[i]
        with guard:
            queued_count -= 1
            start = perf_counter_ns()
        context = []
        if arm in ("persistent", "disabled"):
            with closing(Ghost(path, "fixture")) as ghost:
                if arm == "persistent":
                    context = ghost.context()
                # Disabled means caller suppresses retrieval entirely.
        lookup_ns = perf_counter_ns() - start
        fault = FAULTS[i % 4]
        if arm == "unaided":
            result = dict(answer=None, classification="untested", switched=False, provider="constant")
        else:
            result = route(key, context, fault=fault)
        return {"arm": arm, "i": i, "key": key, "expected": history[key], "injected": fault,
                "queued_at_submit": depth, "queue_ns": start - queued,
                "context_ns": lookup_ns, "records": len(context),
                "exact_context": {r["key"]: r["text"] for r in context} == history,
                "correct": result["answer"] == history[key], "result": result,
                "elapsed_ns": perf_counter_ns() - start}

    raw = []
    with ThreadPoolExecutor(max_workers=4) as workers:
        for i in range(len(tasks)):
            arms = list(ARMS)
            rng.shuffle(arms)
            batch = []
            for a in arms:
                with guard:
                    queued_count += 1
                    batch.append(workers.submit(lookup, (a, i, perf_counter_ns(), queued_count)))
            for j, future in enumerate(batch):
                row = future.result(timeout=15)
                row["submission_order"] = j
                raw.append(row)
    by_arm = {}
    for arm in ARMS:
        data = [d for d in raw if d["arm"] == arm]
        routed = arm != "unaided"
        count = len(data)
        by_arm[arm] = {
            "tasks": count, "exact_recall": sum(d["correct"] for d in data),
            "reconstructions": sum(d["exact_context"] for d in data),
            "task_completion_fraction": sum(d["correct"] for d in data)/count,
            "answered": sum(d["result"]["answer"] is not None for d in data),
            "fault_classification_correct": sum(d["injected"] == d["result"]["classification"]
                                                 for d in data) if routed else None,
            "switches": sum(d["result"]["switched"] for d in data),
            "service": distribution([d["elapsed_ns"] for d in data]),
            "switched_service": distribution([d["elapsed_ns"] for d in data if d["result"]["switched"]]),
            "queue": distribution([d["queue_ns"] for d in data]),
            "context": distribution([d["context_ns"] for d in data]),
        }
    for provider in ("mock-network", "offline"):
        rows = [attempt for d in raw for attempt in d["result"].get("attempts", [])
                if attempt["provider"] == provider]
        by_arm[provider] = {"attempts": len(rows),
                            "accepted": sum(r["status"] == "none" for r in rows),
                            "rejected_malformed": sum(r["status"] == "malformed" for r in rows),
                            "service": distribution([r["wall_ns"] for r in rows])}
    return raw, by_arm


def run():
    tracemalloc.start()
    start, cpu = perf_counter_ns(), process_time_ns()
    try:
        with TemporaryDirectory() as tmp:
            raw, by_arm = _run(Path(tmp) / "memory.db")
        elapsed, used = perf_counter_ns() - start, process_time_ns() - cpu
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    persistent = by_arm["persistent"]
    ok = (persistent["exact_recall"] == persistent["reconstructions"] == 64
          and all(by_arm[a]["answered"] == 0 for a in ARMS[:-1])
          and all(by_arm[a]["fault_classification_correct"] == 64
                  and by_arm[a]["switches"] == 48 for a in ARMS[1:]))
    return {"seed": SEED, "workers": 4, "max_outstanding": 4, "rows": 256,
            "peak_queued": max(d["queued_at_submit"] for d in raw),
            "peak_python_bytes": peak, "wall_ns": elapsed, "process_cpu_ns": used,
            "mean_core_equivalents": used/elapsed, "gpu": "unused, not sampled",
            "raw": raw, "derived": by_arm, "meets_controls": ok}
