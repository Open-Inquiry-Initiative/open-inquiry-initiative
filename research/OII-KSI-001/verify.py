"""Verify immutable evidence through a locally selected scientific validator."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Callable


@dataclass(frozen=True)
class Result:
    status: str
    detail: str
    metrics: dict[str, float]


Validator = Callable[[dict], Result]


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate evidence key")
        result[key] = value
    return result


def verify(root: Path, evidence: dict, validator: Validator) -> Result:
    try:
        path = (root / evidence["location"]).resolve()
        digest = evidence["sha256"]
        if not path.is_relative_to(root.resolve()) or not re.fullmatch("[0-9a-f]{64}", digest):
            return Result("FAIL", "Invalid evidence reference", {})
        with path.open("rb") as stream:
            data = stream.read(4 * 1024 * 1024 + 1)
        if len(data) > 4 * 1024 * 1024 or sha256(data).hexdigest() != digest:
            return Result("FAIL", "Evidence size or digest mismatch", {})
        payload = json.loads(data, object_pairs_hook=unique_object)
        if not isinstance(payload, dict):
            return Result("FAIL", "Evidence must be a JSON object", {})
        return validator(payload)
    except (ImportError, OSError, KeyboardInterrupt) as error:
        return Result("BLOCKED", type(error).__name__, {})
    except (KeyError, ValueError, TypeError, OverflowError, RecursionError) as error:
        return Result("FAIL", type(error).__name__, {})
