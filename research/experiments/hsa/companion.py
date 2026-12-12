"""One scoped synthetic read. No tool calls or changes to companion state."""

from contextlib import closing
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from ghost import Ghost
from progress import Progress, Receipt
import providers


@dataclass(frozen=True)
class Request:
    owner: str
    identity: str
    key: str
    revision: int


def _display(g, row, provider):
    inputs = [row]

    def preference(key, fallback):
        try:
            value = g.read("long_term", "companion/" + key)
        except (PermissionError, LookupError):
            return fallback
        inputs.append(value)
        return value["text"]

    name = json.dumps(preference("name", "GHOST"))
    label = row["kind"].replace("_", " ")
    lines = [f"Companion {name}. Read completed by {provider}.",
             f"Saved text {json.dumps(row['text'])}",
             f"Label {label}. Recorded confidence {row['confidence']}."]
    if preference("style", "brief") == "detail":
        lines.append(f"Source {json.dumps(row['source'])}. Revision {row['version']}.")
    lines.append("No project action taken.")
    return "\n".join(lines), inputs


def continue_project(g: Ghost, request: Request, *, fault="none"):
    anchor = sha256(json.dumps(asdict(request), sort_keys=True).encode()).hexdigest()
    receipts, saves, evidence = {}, [], {}
    monitor = Progress("read_project", anchor, receipts.__getitem__)

    def record(stage, digest=""):
        refs = monitor.refs
        receipts[stage] = Receipt(monitor.task, anchor, stage, refs[-1] if refs else "",
                                  digest or monitor.digest)
        return stage

    def finish(display):
        cp = monitor.checkpoint()
        # Even a digest may reveal a low-entropy value after consent changes.
        events = [asdict(receipts[r]) for r in cp.refs] if cp.state == "completed" else []
        return dict(state=cp.state, display=display, checkpoint=asdict(cp),
                    evidence=evidence if cp.state == "completed" else {},
                    receipts=events, retries=saves)

    def block(problem):
        cp = monitor.recover(problem, ("current permitted project step",),
                             allowed=lambda *_: False, routes={}, save=lambda _: None)
        return finish(f"Read blocked ({cp.problem}). {cp.explanation}")

    def current():
        if (request.owner, request.identity) != (g.owner, g.identity):
            raise PermissionError
        row = g.read("project", request.key)
        if row["version"] != request.revision:
            raise LookupError
        return row

    result = {}

    def execution(reply):
        if (type(reply) is not dict or reply.get("state") != "executed"
                or reply.get("provider") not in ("mock-network", "offline")
                or reply.get("trusted_instruction") is not False
                or type(reply.get("answer")) is not str):
            raise ValueError("invalid read result")
        result.update(reply)
        digest = sha256((anchor + reply["answer"]).encode()).hexdigest()
        return record("executed", digest)

    def retry(_):
        reply = providers.execute(providers.Job(request.key), [current()], budget=1,
                                  grant=providers.Grant(request.key, ("offline",)),
                                  ready={"context_ready"})
        return execution(reply)

    try:
        if (type(request.key) is not str or not request.key.strip() or type(request.revision) is not int
                or request.revision < 1):
            return block("ambiguous")
        monitor.advance(record("understood"))
        selected = current()
        monitor.advance(record("planned"))
        monitor.advance(record("started"))
        try:
            reply = providers.route(request.key, [selected.copy()], fault=fault)
            monitor.advance(execution(reply))
        except ConnectionError:
            cp = monitor.recover("unavailable", ("router",), routes={"local_check": retry},
                                 allowed=lambda *_: current() == selected,
                                 save=lambda cp: saves.append(asdict(cp)))
            if cp.problem:
                return finish("Read blocked. " + cp.explanation)
        row = current()
        evidence.update(provider=result["provider"], revision=row["version"],
                        expected=sha256((anchor + row["text"]).encode()).hexdigest(),
                        observed=monitor.digest)
        monitor.advance(record("evidence"))
        if row != selected or result["answer"] != row["text"] or evidence["expected"] != monitor.digest:
            return block("handoff_failed")
        monitor.advance(record("verified"))
        text, inputs = _display(g, row, result["provider"])
        g.check_snapshot(*inputs)
        monitor.advance(record("completed"))
        return finish(text)
    except PermissionError:
        return block("denied")
    except LookupError:
        return block("stale")
    except (OSError, sqlite3.Error):
        return block("unavailable")
    except (TypeError, ValueError):
        return block("handoff_failed")


def demo():
    request = Request("synthetic", "demo", "demo/step", 1)
    with TemporaryDirectory() as root:
        path = Path(root) / "demo.db"
        with closing(Ghost.create(path, request.owner, request.identity)) as g:
            for key, text in [("companion/name", "Iris"), ("companion/style", "detail")]:
                g.grant("long_term", key)
                g.put("long_term", key, text, expected=0, source="fixture")
            g.grant("project", request.key)
            g.put("project", request.key, "Review synthetic trial 3.", source="fixture",
                  kind="generated_hypothesis", confidence=.6, expected=0)
        with closing(Ghost(path, request.owner)) as g:
            return [continue_project(g, request, fault=fault) for fault in ("none", "network")]


if __name__ == "__main__":
    for report in demo():
        print(report["display"])
        print("Receipt stages", ", ".join(report["checkpoint"]["refs"]))
