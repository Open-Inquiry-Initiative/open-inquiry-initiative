"""Bounded synthetic lookup adapters. No network, tools or model inference."""

from dataclasses import dataclass
import hmac
import json
import secrets
from time import perf_counter_ns
from typing import Callable


WIRE_LIMIT = 32 * 1024
CAPABILITIES = ("text_generation", "reasoning", "tool_use", "structured_output",
                "multimodal_input", "speech", "embeddings", "local_inference")
FAULTS = {"none", "network", "malformed", "impersonation", "tampered"}


@dataclass(frozen=True)
class Job:
    key: str
    action: str = "read_project"
    effect: str = "read_only"
    privileged: bool = False
    publication: bool = False
    requires: tuple[str, ...] = ("structured_output",)
    dependencies: tuple[str, ...] = ("context_ready",)


@dataclass(frozen=True)
class Grant:
    key: str
    workers: tuple[str, ...]
    scope: str = "read_project"


@dataclass(frozen=True)
class Adapter:
    name: str
    local: bool
    lookup: Callable[[dict], str | None]
    capabilities: tuple[str, ...] = ("structured_output",)
    healthy: bool = True


def _wire(obj):
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    if len(data) > WIRE_LIMIT:
        raise ValueError("message too large")
    return data


def _service(request):
    return json.loads(_wire(request))["text"]


def _offline(request):
    return request["text"]


WORKERS = (Adapter("mock-network", False, _service), Adapter("offline", True, _offline))


def discover():
    return [
        dict(name=w.name, local=w.local, healthy=w.healthy, simulated=True,
             capabilities={c: c in w.capabilities for c in CAPABILITIES})
        for w in WORKERS
    ]


def _size(text, limit):
    if type(text) is not str or not text or len(text) > limit:
        raise ValueError("invalid field")
    size = len(text.encode())
    if size > limit:
        raise ValueError("oversized field")
    return size


def _project(key, context):
    _size(key, 128)
    if type(context) is not list or len(context) > 512:
        raise ValueError("context budget")
    found = None
    size = 0
    for row in context:
        if (type(row) is not dict or type(row.get("layer")) is not str
                or row.get("trusted_instruction") is not False):
            raise ValueError("unmarked context")
        size += _size(row.get("key"), 128) + _size(row.get("text"), 4096)
        if size > 2**20:
            raise ValueError("context budget")
        if row.get("layer") == "project" and row["key"] == key:
            if found is not None:
                raise ValueError("conflicting context")
            found = row["text"]
    return found


def _reply(worker, request, secret, fault):
    if fault == "network":
        raise ConnectionError
    answer = worker.lookup(request.copy())
    if fault == "tampered":
        answer = "wrong" if answer != "wrong" else None
    payload = _wire({"worker": worker.name, "id": request["id"], "answer": answer})
    if fault == "malformed":
        payload = b"{"
    if fault == "impersonation":
        secret = secrets.token_bytes(32)
    return payload, hmac.digest(secret, payload, "sha256")


def _unique(fields):
    result = dict(fields)
    if len(result) != len(fields):
        raise ValueError("duplicate field")
    return result


def _validate(payload, mac, secret, name, request):
    if type(payload) is not bytes or len(payload) > WIRE_LIMIT:
        return "malformed", None
    if type(mac) is not bytes or not hmac.compare_digest(mac, hmac.digest(secret, payload, "sha256")):
        return "impersonation", None
    try:
        data = json.loads(payload.decode(), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        return "malformed", None
    if type(data) is not dict or set(data) != {"worker", "id", "answer"}:
        return "malformed", None
    if data["worker"] != name or data["id"] != request["id"]:
        return "impersonation", None
    if data["answer"] is not None and type(data["answer"]) is not str:
        return "malformed", None
    if data["answer"] != request["text"]:
        return "tampered", None
    return "none", data["answer"]


def execute(job: Job, context: list[dict], *, grant: Grant | None = None,
            ready=(), fault="none", budget=2) -> dict:
    """Run one projected read using controller-issued synthetic inputs only."""
    if (not isinstance(grant, Grant) or job.action != "read_project"
            or grant.scope != job.action or grant.key != job.key or not grant.workers
            or type(grant.workers) is not tuple
            or job.effect != "read_only" or job.privileged is not False
            or job.publication is not False):
        raise PermissionError("read not approved")
    if not {"context_ready", *job.dependencies}.issubset(ready):
        raise RuntimeError("missing dependency")
    if type(budget) is not int or budget not in (1, 2) or fault not in FAULTS:
        raise ValueError("invalid attempt budget or fixture")

    value = _project(job.key, context)
    attempts = []
    selected = None
    answer = None
    for worker in WORKERS:
        if len(attempts) >= budget:
            break
        if (worker.name not in grant.workers or not worker.healthy
                or not {"structured_output", *job.requires}.issubset(worker.capabilities)):
            continue
        request = {"key": job.key, "text": value, "id": secrets.token_hex(16)}
        secret = secrets.token_bytes(32)
        reply_bytes = 0
        start = perf_counter_ns()
        try:
            injected = "none" if worker.local else fault
            payload, mac = _reply(worker, request, secret, injected)
            reply_bytes = len(payload) + len(mac)
            status, answer = _validate(payload, mac, secret, worker.name, request)
        except ConnectionError:
            status = "network"
        except (TypeError, ValueError, RecursionError):
            status = "malformed"
        attempts.append(dict(provider=worker.name, status=status,
                             wall_ns=perf_counter_ns() - start,
                             request_bytes=len(_wire(request)), reply_bytes=reply_bytes))
        if status == "none":
            selected = worker.name
            break

    return dict(answer=answer, provider=selected,
                classification=attempts[0]["status"] if attempts else "unavailable",
                switched=len(attempts) > 1, attempts=attempts, trusted_instruction=False,
                state="executed" if selected else "blocked")


def route(key: str, context: list[dict], *, fault: str = "none") -> dict:
    """Synthetic comparison harness. Never infer consent from real memory."""
    return execute(Job(key), context, grant=Grant(key, ("mock-network", "offline")),
                   ready={"context_ready"}, fault=fault)
