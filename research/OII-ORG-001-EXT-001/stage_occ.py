from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sys

HERE = Path(__file__).resolve().parent
RUN_ID = "OII-ORG-001-EXT-001-20261130"
ARTIFACTS = ("ADAPTER.md", "HANDOFF.md", "REPORT.md", "SOURCES.md",
             "baseline.py", "test_baseline.py", "results.json", "stage_occ.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    return {
        "version": 1, "id": RUN_ID, "provider": "codex", "phase": "overnight",
        "gate": "G00-G07", "outcome": "reported-partial",
        "summary": ("Bounded pass checkpoint. Synthetic baseline executed. "
                    "Biological reproduction blocked. Independent qualification pending."),
        "provenance": ("GitHub issue Open-Inquiry-Initiative/open-inquiry-initiative#23. "
                       "Portfolio base c9be3738117e3e903e09405a307fb896059cfc24. "
                       "CPython 3.15.2 on Windows AMD64."),
        "artifacts": [{"name": name, "sha256": digest(HERE / name)} for name in ARTIFACTS],
    }


def stage(destination):
    destination.mkdir()
    attachments = destination / "artifacts" / RUN_ID
    attachments.mkdir(parents=True)
    record = manifest()
    for item in record["artifacts"]:
        name = item["name"]
        copyfile(HERE / name, attachments / name)
    (destination / f"{RUN_ID}.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
