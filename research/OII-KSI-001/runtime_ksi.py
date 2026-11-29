"""Local KSI domain adapter for an explicitly supplied pinned AMP export."""
import argparse
from hashlib import sha256
import importlib
import os
from pathlib import Path
import sys
import time
import json

from vortex import CAPABILITY, NU, capability, compute, reference, verdict
from run import write_json
from verify import verify


def config():
    return {"objective": {"id": CAPABILITY}, "context": [],
            "milestones": [{"id": CAPABILITY, "requires": []}],
            "capabilities": [{"id": key, "cost": 1} for key in ("build", "test")],
            "authorization": {"allowed": ["build", "test"]}, "budget": {"units": 3}}


class Domain:
    def __init__(self, root, fault):
        self.root = root
        self.fault = fault
        self.identity = [capability()["id"], fault, {
            name: sha256((Path(__file__).parent / name).read_text(encoding="utf-8").encode()).hexdigest()
            for name in ("runtime_ksi.py", "vortex.py", "verify.py")
        }]

    def apply(self, milestone, action, node, current):
        artifact = self.root / "vortex.json"
        if action == "build":
            if self.fault == "missing":
                try:
                    importlib.import_module("_ksi_fixture_intentionally_missing_solver")
                except ModuleNotFoundError as error:
                    if error.name != "_ksi_fixture_intentionally_missing_solver":
                        raise
                    return {"signal": "dependency", "code": type(error).__name__}
                raise RuntimeError("Missing dependency fixture unexpectedly available")
            write_json(artifact, compute(NU * (1.02 if self.fault == "shared" else 1.0)))
            output = reference(artifact)
            if self.fault == "corrupt":
                with artifact.open("ab") as stream:
                    stream.write(b" ")
            return {"signal": "open", "output": output}
        if os.environ.get("KSI_PAUSE_BEFORE_VERIFY") == "1":
            (self.root / "kill-ready").write_text("uncommitted verification", encoding="utf-8")
            time.sleep(60)
        result = verify(self.root, current(milestone["id"]), verdict)
        return {"signal": {"PASS": "pass", "FAIL": "failed", "BLOCKED": "blocked"}[result.status],
                "verdict": result.status, "detail": result.detail}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lane", choices=("amp", "direct"))
    parser.add_argument("amp_export", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("fault", choices=("clean", "shared", "corrupt", "missing"))
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.amp_export.resolve()))
    from amp.runtime import Run, digest, write_json as durable_write

    root = args.root
    checkpoint = root / "checkpoint.json"
    domain = Domain(root, args.fault)
    if args.lane == "amp":
        job = Run(config(), "B", domain)
        if args.resume:
            job.restore(json.loads(checkpoint.read_bytes()))
        else:
            root.mkdir(parents=True)
        result = job.execute(checkpoint)
        evidence = result["payload"]["state"]["evidence"]
        records = [{"action": record["action"], **record["result"]} for record in evidence]
    else:
        identity = digest(domain.identity)
        records = []
        if args.resume:
            saved = json.loads(checkpoint.read_bytes())
            if saved["identity"] != identity or saved["digest"] != digest(saved["records"]):
                raise ValueError("Direct checkpoint mismatch")
            records = saved["records"]
        else:
            root.mkdir(parents=True)
        if not records:
            records.append({"action": "build", **domain.apply({}, "build", {}, None)})
            durable_write(checkpoint, {"identity": identity, "records": records,
                                       "digest": digest(records)})
        if len(records) == 1 and records[0]["signal"] == "open":
            records.append({"action": "test", **domain.apply(
                {"id": CAPABILITY}, "test", {}, lambda _: records[0]["output"]
            )})
            durable_write(checkpoint, {"identity": identity, "records": records,
                                       "digest": digest(records)})
    (root / "evidence.json").write_bytes(
        (json.dumps(records, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    )


if __name__ == "__main__":
    main()
