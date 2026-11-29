"""Read a versioned capability registry and verify its local evidence inventory."""
from hashlib import sha256
import json
from pathlib import Path
import re

TEXT = ("id", "discipline", "mechanism", "hypothesis", "reproduction_status",
        "computational_requirements", "licensing", "integration_constraints",
        "qualification_status", "independent_verification")
LISTS = ("acceptance_criteria", "negative_results", "limitations", "dependencies")


def load_registry(path):
    registry = json.loads(path.read_bytes())
    if type(registry["version"]) is not int or registry["version"] != 1:
        raise ValueError("Unsupported registry version")
    entries = registry["capabilities"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing capabilities")
    ids = set()
    for entry in entries:
        for field in TEXT:
            if not isinstance(entry[field], str) or not entry[field].strip():
                raise ValueError(f"Invalid capability field: {field}")
        for field in LISTS:
            if not isinstance(entry[field], list) or not all(
                isinstance(value, str) and value.strip() for value in entry[field]
            ):
                raise ValueError(f"Invalid list: {field}")
        if entry["id"] in ids or not entry["acceptance_criteria"]:
            raise ValueError("Duplicate capability or missing acceptance criteria")
        ids.add(entry["id"])
        if not isinstance(entry["sources"], list) or not entry["sources"]:
            raise ValueError("Missing source provenance")
        for source in entry["sources"]:
            if not all(isinstance(source[key], str) and source[key].strip()
                       for key in ("identifier", "version", "provenance")):
                raise ValueError("Incomplete source provenance")
        if not isinstance(entry["evidence"], list):
            raise ValueError("Invalid evidence inventory")
        for item in entry["evidence"]:
            root = path.parent.resolve()
            target = (root / item["location"]).resolve()
            if (not target.is_relative_to(root) or not re.fullmatch("[0-9a-f]{64}", item["sha256"])
                    or sha256(target.read_bytes()).hexdigest() != item["sha256"]):
                raise ValueError(f"Invalid evidence: {item['location']}")
    return registry


if __name__ == "__main__":
    import sys

    registry = load_registry(Path(sys.argv[1]))
    print(f"Verified registry v{registry['version']} with {len(registry['capabilities'])} capabilities")
