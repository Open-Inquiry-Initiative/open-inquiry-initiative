"""Write hashes and OCC v1 synthetic worker packets for this checkpoint."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    raw = EVIDENCE / "hds.json"
    hds = json.loads(raw.read_text(encoding="utf-8-sig"))
    hds.pop("raw")
    hds.pop("label_key")
    hds["full_transcript_sha256"] = sha(raw)
    (EVIDENCE / "hds-summary.json").write_text(json.dumps(hds, indent=2) + "\n", encoding="utf-8")
    packets = ROOT / "occ-packets"
    records = [
        ("r-os-kse-001.local-v1", "R-OS-KSE-001", ["scale.json", "resilience.txt", "browser.json"]),
        ("oii-hds-001.synthetic-v1", "OII-HDS-001", ["hds-summary.json"]),
    ]
    for run_id, gate, names in records:
        destination = packets / "artifacts" / run_id
        destination.mkdir(parents=True, exist_ok=True)
        artifacts = []
        for name in names:
            target = destination / name
            shutil.copyfile(EVIDENCE / name, target)
            artifacts.append(dict(name=name, sha256=sha(target)))
        manifest = dict(version=1, id=run_id, provider="local-computational-runner",
                        phase="ad-hoc", gate=gate, outcome="reported-partial",
                        summary="Synthetic checkpoint executed. Formal qualification remains open.",
                        provenance="Checkpoint local-v1. Reproduction commands and scope in README.md; file digests in SHA256SUMS.",
                        artifacts=artifacts)
        (packets / (run_id + ".json")).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    files = [*ROOT.glob("*.py"), *ROOT.glob("*.md"), ROOT/"protocol.json",
             ROOT/"observatory.html", *EVIDENCE.glob("*"),
             *(path for path in packets.rglob("*") if path.is_file())]
    (ROOT/"SHA256SUMS").write_text("".join(
        f"{sha(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in sorted(files)
    ), encoding="utf-8")

if __name__ == "__main__":
    main()
