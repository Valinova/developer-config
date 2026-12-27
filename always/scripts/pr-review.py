#!/usr/bin/env python3
"""Inventory a local three-dot diff or reconcile a private path-coverage receipt."""
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import NoReturn


def invalid(message: str) -> NoReturn:
    print(message, file=sys.stderr)
    sys.exit(2)


def git(failure: str, *args: str) -> bytes:
    # Don't inherit repository redirects, credentials or alternate Git configuration.
    env = {
        "PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": os.devnull,
        "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "", "GIT_OPTIONAL_LOCKS": "0",
    }
    try:
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false",
             "-c", "advice.graftFileDeprecated=false", "-c", "core.warnAmbiguousRefs=true", *args],
            env=env, stdin=subprocess.DEVNULL, capture_output=True,
        )
    except OSError:
        invalid("Cannot run Git.")
    # rev-parse can succeed while warning that a short ref is ambiguous.
    if result.returncode or result.stderr:
        invalid(failure)
    return result.stdout


def commit(ref: str) -> str:
    return git("Expected an unambiguous local commit for each ref.",
               "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode("ascii").strip()


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        invalid("Duplicate receipt key.")
    return obj


def check(path: Path, base: str, head: str, count: int) -> None:
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError, RecursionError):
        invalid("Cannot read a JSON receipt.")
    if not isinstance(receipt, dict) or receipt.keys() != {"base", "head", "examined", "gaps"}:
        invalid("Expected exactly base, head, examined and gaps.")
    if receipt["base"] != base or receipt["head"] != head:
        invalid("Receipt does not match the pinned commits.")

    missing = set(range(1, count + 1))
    gaps = []
    for group in ("examined", "gaps"):
        if not isinstance(receipt[group], dict):
            invalid("Expected a mapping of descriptions to ID lists.")
        for label, ids in receipt[group].items():
            if not label.strip() or not isinstance(ids, list) or not ids:
                invalid("Provide a description and at least one ID for each group.")
            for number in ids:
                if type(number) is not int or number not in missing:
                    invalid("Invalid or repeated inventory ID.")
                missing.remove(number)
            if group == "gaps":
                gaps.extend(ids)
    if missing or gaps:
        print(f"Missing IDs {sorted(missing)}. Gap IDs {sorted(gaps)}.", file=sys.stderr)
        sys.exit(1)


def main(args: list[str]) -> None:
    if len(args) != 2 and not (len(args) == 4 and args[2] == "--check"):
        invalid("Usage: pr-review.py BASE HEAD [--check PATH]")
    base, head = map(commit, args[:2])
    forks = git("No local merge base.", "merge-base", "--all", base, head).splitlines()
    if len(forks) != 1:
        invalid("Expected a single merge base.")
    fork = forks[0].decode("ascii")
    raw = git("Cannot enumerate the committed changes.",
              "diff-tree", "-r", "-z", "--no-commit-id", "--name-status", "--no-renames",
              "--no-relative", "--ignore-submodules=none", "--no-ext-diff", "--no-textconv",
              fork, head, "--")
    if not raw:
        invalid("The review diff is empty.")
    fields = raw.removesuffix(b"\0").split(b"\0")
    paths = sorted(zip(fields[1::2], fields[::2], strict=True))
    if len(args) == 4:
        check(Path(args[3]), base, head, len(paths))
        return
    print(json.dumps({"base": base, "head": head, "merge_base": fork}))
    for number, (path, status) in enumerate(paths, 1):
        print(json.dumps({"id": number, "path": path.decode("utf-8", "surrogateescape"),
                          "status": status.decode("ascii")}))


if __name__ == "__main__":
    main(sys.argv[1:])
