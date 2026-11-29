"""Check the public registry, immutable OCC artifacts and published benchmark."""
import json

from registry import load_registry
from verify import verify
from vortex import ROOT, reference, verdict


def main():
    registry = load_registry(ROOT / "registry.json")
    occ = ROOT / "occ"
    total = 0
    for packet in sorted(occ.glob("ksi-cycle*.json")):
        payload = json.loads(packet.read_bytes())
        if payload["version"] != 1 or packet.stem != payload["id"]:
            raise ValueError(f"Invalid OCC identity: {packet.name}")
        for artifact in payload["artifacts"]:
            directory = occ / "artifacts" / packet.stem
            if artifact != {"name": artifact["name"], "sha256": reference(directory / artifact["name"])["sha256"]}:
                raise ValueError(f"OCC artifact mismatch: {packet.name} / {artifact['name']}")
            total += 1
    directory = occ / "artifacts" / "ksi-cycle004"
    archived = json.loads((directory / "science.json").read_bytes())
    for name, label in (("vortex.json", "clean"), ("biased.json", "biased")):
        result = verify(directory, reference(directory / name), verdict)
        if result.status != archived[label]["status"]:
            raise ValueError(f"Scientific verdict mismatch: {name}")
    print(f"Registry v{registry['version']}, {total} OCC hashes, and archived vortex verdicts verified")


if __name__ == "__main__":
    main()
