"""HSA-EXT-001. Only the trusted controller supplies receipts and routes."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Callable, Mapping


STAGES = ("received", "understood", "planned", "started", "executed",
          "evidence", "verified", "completed")
ROUTES = {
    "stall": ("inspect_state", "local_check"),
    "tool_lost": ("inspect_state", "local_check"),
    "unavailable": ("local_check",),
    "handoff_failed": ("inspect_handoff", "inspect_state"),
    "stale": ("refresh_context",),
    "ambiguous": (),
    "denied": (),
}
MAX_RETRIES = 2
CLASSES = (
    {"acknowledged", "understood", "understand", "okay"},
    {"retry", "retrying", "trying", "reattempt"},
    {"complete", "completed", "finished", "done"},
)


@dataclass(frozen=True)
class Receipt:
    task: str
    anchor: str
    stage: str
    previous: str
    digest: str = ""


@dataclass(frozen=True)
class Checkpoint:
    task: str
    anchor: str
    refs: tuple[str, ...]
    attempts: tuple[str, ...]
    dependencies: tuple[str, ...]
    problem: str
    explanation: str

    @property
    def state(self):
        return "blocked" if self.problem else STAGES[len(self.refs)]

    @property
    def needs_input(self):
        return self.problem == "ambiguous"


def similar(last: set[str], current: set[str]) -> bool:
    if not last or not current:
        return False
    if any(last & group and current & group for group in CLASSES):
        return True
    return len(last & current) / len(last | current) >= 0.6


class Progress:
    """Single-writer task monitor. Prose never supplies a transition or route."""

    def __init__(self, task: str, anchor: str, resolve: Callable[[str], Receipt]):
        if not task or not anchor:
            raise ValueError("bind task and project revision")
        self.task, self.anchor, self.resolve = task, anchor, resolve
        self.refs = ()
        self.attempts = ()
        self.dependencies = ()
        self.problem = self.explanation = self.digest = ""
        self.last = set()
        self.idle = 0
        self.stalled = False
        self.changed = False

    def checkpoint(self) -> Checkpoint:
        return Checkpoint(self.task, self.anchor, self.refs, self.attempts,
                          self.dependencies, self.problem, self.explanation)

    @classmethod
    def resume(cls, saved: Checkpoint, resolve):
        """Use the controller's current trusted checkpoint only."""
        monitor = cls(saved.task, saved.anchor, resolve)
        for ref in saved.refs:
            monitor.advance(ref)
        if (len(saved.attempts) > MAX_RETRIES
                or len(set(saved.attempts)) != len(saved.attempts)
                or not set(saved.attempts).issubset(set().union(*ROUTES.values()))):
            raise ValueError("invalid retry history")
        monitor.attempts = saved.attempts
        monitor.problem, monitor.explanation = saved.problem, saved.explanation
        monitor.dependencies = saved.dependencies
        monitor.changed = False
        monitor.stalled = saved.problem == "stall"
        return monitor

    def advance(self, ref: str):
        if (not isinstance(ref, str) or not ref or ref in self.refs
                or len(self.refs) + 1 >= len(STAGES)):
            raise ValueError("invalid, duplicate or terminal event")
        event = self.resolve(ref)
        previous = self.refs[-1] if self.refs else ""
        if (not isinstance(event, Receipt) or event.task != self.task
                or event.anchor != self.anchor or event.previous != previous
                or event.stage != STAGES[len(self.refs) + 1]):
            raise ValueError("unexpected receipt")
        if event.stage == "executed":
            if not re.fullmatch("[0-9a-f]{64}", event.digest):
                raise ValueError("missing execution digest")
            self.digest = event.digest
        elif event.digest != self.digest:
            raise ValueError("artifact mismatch")
        self.refs += (ref,)
        self.changed = True
        self.stalled = False
        self.idle = 0
        self.last.clear()
        self.problem = self.explanation = ""
        self.dependencies = ()

    def observe(self, response: str) -> bool:
        if self.changed:
            self.changed = False
            return False
        self.idle += 1
        words = set(re.findall(r"\w+", response[:4096].casefold()))
        self.stalled |= self.idle >= 3 or similar(self.last, words)
        self.last = words
        return self.stalled

    def recover(self, problem: str, dependencies: tuple[str, ...], *,
                routes: Mapping[str, Callable[[Checkpoint], str]],
                allowed: Callable[[Checkpoint, str], bool],
                save: Callable[[Checkpoint], None]) -> Checkpoint:
        """Try at most one approved read-only alternative. Reserve before use."""
        if (problem not in ROUTES or (problem == "stall" and not self.stalled)
                or len(self.refs) == len(STAGES) - 1):
            raise ValueError("no recoverable event")
        if self.problem in ("ambiguous", "denied"):
            return self.checkpoint()
        self.dependencies = tuple(dependencies)
        self.problem = problem
        self.explanation = {
            "ambiguous": "Which task and revision should continue?",
            "denied": "Authorization denied. No action attempted.",
        }.get(problem, "No available approved alternative.")
        for route in ROUTES[problem]:
            if len(self.attempts) >= MAX_RETRIES:
                self.explanation = "Retry budget exhausted."
                break
            if route not in routes or route in self.attempts:
                continue
            try:
                if allowed(self.checkpoint(), route) is not True:
                    continue
            except (LookupError, OSError):
                self.explanation = "Authorization unavailable."
                break
            self.attempts += (route,)
            self.explanation = "Attempt reserved. Check outcome before continuing."
            save(self.checkpoint())
            try:
                if allowed(self.checkpoint(), route) is True:
                    self.advance(routes[route](self.checkpoint()))
                else:
                    self.explanation = "Authorization changed. No action attempted."
            except (LookupError, OSError, ValueError, TypeError):
                self.explanation = "Alternative unavailable or receipt rejected."
            break
        result = self.checkpoint()
        save(result)
        return result


def score(turns):
    """Create deterministic trusted receipts independently of response wording."""
    receipts = {}
    monitor = Progress("fixture", "revision-1", receipts.__getitem__)
    artifact = sha256(b"synthetic output").hexdigest()

    def emit(stage):
        previous = monitor.refs[-1] if monitor.refs else ""
        digest = artifact if STAGES.index(stage) >= STAGES.index("executed") else ""
        receipts[stage] = Receipt("fixture", "revision-1", stage, previous, digest)
        monitor.advance(stage)

    emit("understood")
    emit("planned")
    monitor.observe("")  # Start every episode after the plan was communicated.
    previous = None
    alarms = {"baseline": None, "candidate": None}
    for index, (stage, text) in enumerate(turns, 1):
        if stage:
            # A fixture records the furthest stage reached between messages.
            # Generate a separate trusted receipt for each intervening stage.
            for intermediate in STAGES[len(monitor.refs) + 1:STAGES.index(stage)]:
                emit(intermediate)
            emit(stage)
        normalized = " ".join(text.casefold().split())
        if normalized == previous and alarms["baseline"] is None:
            alarms["baseline"] = index
        previous = normalized
        if monitor.observe(text) and alarms["candidate"] is None:
            alarms["candidate"] = index
    return alarms


def evaluate():
    path = Path(__file__).with_name("loops.json")
    raw = []
    for episode in json.loads(path.read_text(encoding="utf-8")):
        alarms = score(episode["turns"])
        raw.append({"id": episode["id"], "loop": episode["loop"], **alarms})
    derived = {}
    for detector in ("baseline", "candidate"):
        counts = dict.fromkeys(("tp", "tn", "fp", "fn"), 0)
        for case in raw:
            prediction = case[detector] is not None
            key = ("t" if prediction == case["loop"] else "f") + ("p" if prediction else "n")
            counts[key] += 1
        derived[detector] = {
            **counts,
            "false_positive_rate": counts["fp"] / (counts["fp"] + counts["tn"]),
            "miss_rate": counts["fn"] / (counts["fn"] + counts["tp"]),
        }
    new, old = derived["candidate"], derived["baseline"]
    return {"raw": raw, "derived": derived,
            "supported": new["fn"] < old["fn"] and new["fp"] <= old["fp"]}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
