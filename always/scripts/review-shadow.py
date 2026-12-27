#!/usr/bin/env python3
"""Freeze one private observation for a pinned PR comparison."""
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

PHASES = ("risk", "local", "outcome")


def invalid(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        invalid("Duplicate JSON key.")
    return obj


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(phase, data):
    if not isinstance(data, dict):
        invalid("Expected a JSON object.")
    if phase == "risk":
        if (data.keys() != {"risk", "reason"} or not text(data["reason"])
                or data["risk"] not in ("low", "normal", "high", "critical")):
            invalid("Invalid risk or reason.")
    elif phase == "local":
        if (data.keys() != {"status", "report"} or not text(data["report"])
                or data["status"] not in ("complete", "incomplete")):
            invalid("Invalid local status or report.")
    else:
        if (data.keys() != {"status", "note", "cost_usd", "findings"} or not text(data["note"])
                or data["status"] not in ("paired", "unpaired") or not isinstance(data["findings"], list)):
            invalid("Invalid outcome.")
        cost = data["cost_usd"]
        if cost is not None and (type(cost) not in (float, int) or cost < 0 or not math.isfinite(cost)):
            invalid("Expected a nonnegative finite cost or null.")
        for item in data["findings"]:
            if (not isinstance(item, dict) or item.keys() != {"issue", "source", "impact", "decision"}
                    or not text(item["issue"]) or item["source"] not in ("local", "hosted", "both")
                    or item["impact"] not in ("minor", "material")
                    or item["decision"] not in ("fixed", "accepted", "declined", "unresolved")):
                invalid("Invalid finding.")


def main(args):
    if len(args) != 5 or args[-1] not in PHASES:
        invalid("Usage: review-shadow.py OWNER/REPO PR BASE HEAD risk|local|outcome")
    repo, pr, base, head, phase = args
    if (not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*/[A-Za-z0-9_.-]+", repo)
            or repo.split("/")[1] in (".", "..") or not re.fullmatch("[1-9][0-9]*", pr)
            or not all(re.fullmatch("[0-9a-fA-F]{40}", sha) for sha in (base, head))):
        invalid("Expected a repository, positive PR number and two full commit IDs.")
    identity = dict(repo=repo.lower(), pr=int(pr), base=base.lower(), head=head.lower())
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"), object_pairs_hook=unique_object)
    validate(phase, data)

    directory = Path.home()
    parts = (".local", "state", "pr-review-shadow", *identity["repo"].split("/"), pr, identity["head"])
    for index, component in enumerate(parts):
        directory /= component
        directory.mkdir(mode=0o700, exist_ok=True)
        info = directory.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & (0o022 if index < 2 else 0o077)):
            invalid("Unsafe state directory.")

    step = PHASES.index(phase)
    if any(os.path.lexists(directory / (later + ".json")) for later in PHASES[step + 1:]):
        invalid("Cannot backfill an earlier phase.")
    for earlier in PHASES[:step]:
        path = directory / (earlier + ".json")
        if path.is_symlink() or not path.is_file():
            invalid(f"Missing or unsafe {earlier} record.")
        prior = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if (not isinstance(prior, dict) or not text(prior.pop("frozen_at", None))
                or any(prior.pop(key, None) != value for key, value in identity.items())):
            invalid(f"Invalid or mismatched {earlier} record.")
        validate(earlier, prior)
        if earlier == "local" and prior["status"] == "incomplete" and data["status"] == "paired":
            invalid("An incomplete local report cannot be paired.")

    destination = directory / (phase + ".json")
    record = identity | {"frozen_at": datetime.now(timezone.utc).isoformat(timespec="seconds")} | data
    # Only link a fully written record. A competing freeze cannot replace it.
    with tempfile.NamedTemporaryFile(mode="w", dir=directory, encoding="utf-8") as tmp:
        json.dump(record, tmp, allow_nan=False)
        tmp.write("\n")
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, destination)
    print(destination)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except FileExistsError:
        invalid("Record or path already exists.")
    except OSError:
        invalid("Cannot read or freeze review evidence.")
    except (ValueError, OverflowError, RecursionError):
        invalid("Invalid JSON or number.")
