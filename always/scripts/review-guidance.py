#!/usr/bin/env python3
"""Render one set of path instructions for CodeRabbit and Greptile, offline."""

import argparse
import json
from pathlib import Path
import re
import sys
import tempfile


BASE = Path(__file__).resolve().parents[2] / "review/base.json"
KEY = "  path_instructions:"
BEGIN = "    # BEGIN shared-review"
END = "    # END shared-review"
HEADER = "<!-- .review.json + review/base.json -->\n"


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or obj.keys() - set(optional) != required:
        raise ValueError("Invalid review fields, expected " + ", ".join(sorted(required)))


def text(value):
    if not isinstance(value, str) or not value.strip() or re.search(
        r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u2028\u2029]", value
    ):
        raise ValueError("Expected nonempty review text with LF line breaks")
    return value.strip()


def instructions(local):
    base = read_json(BASE)
    fields(base, {"all", "tests"})
    fields(local, {"language", "all", "tests"}, optional={"docs"})
    fields(local["tests"], {"path", "instructions"})
    lang = local["language"]
    if lang not in ("pt", "en"):
        raise ValueError("Expected language en or pt")
    glob = text(local["tests"]["path"])
    if "\n" in glob or "`" in glob:
        raise ValueError("Expected a single-line test glob without backticks")

    def extend(scope, extra):
        rows = base[scope]
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"Expected shared rules for {scope}")
        shared = []
        for row in rows:
            fields(row, {"en", "pt"})
            translations = {k: text(v) for k, v in row.items()}
            shared.append(translations[lang])
        return "\n".join([*shared, text(extra)])

    blocks = [("**/*", extend("all", local["all"])),
              (glob, extend("tests", local["tests"]["instructions"]))]
    if "docs" in local:
        blocks.append(("docs/**", text(local["docs"])))
    return blocks


def coderabbit(source, blocks):
    lines = source.decode().splitlines(keepends=True)
    plain = [line.rstrip("\r\n") for line in lines]
    if (plain.count(BEGIN) != 1 or plain.count(END) != 1
            or sum(line.startswith(KEY) for line in plain) != 1):
        raise ValueError("Expected one path_instructions key and one pair of shared-review markers")
    start, end = plain.index(BEGIN), plain.index(END)
    if not 0 < start < end or plain[start - 1] != KEY:
        raise ValueError("Misplaced shared-review markers")
    if any(line.strip() and not line.startswith("    ") for line in plain[start + 1:end]):
        raise ValueError("Shared-review markers cross a settings boundary")
    newline = lines[start][len(BEGIN):]
    body = []
    for glob, rules in blocks:
        body.extend([f"    - path: {json.dumps(glob, ensure_ascii=False)}",
                     "      instructions: |-"])
        body.extend("        " + line for line in rules.split("\n"))
    lines[start + 1:end] = [line + newline for line in body]
    return "".join(lines).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    local = args.repo / ".review.json"
    rabbit = args.repo / ".coderabbit.yaml"
    rules = args.repo / ".greptile/rules.md"
    for path in (args.repo, local, rabbit, rules.parent, rules):
        if path.is_symlink():
            raise ValueError(f"Refusing symlink {path}")
    blocks = instructions(read_json(local))
    source = rabbit.read_bytes()
    existing = rules.read_bytes() if rules.exists() else None
    if existing is not None and not existing.startswith(HEADER.encode()):
        raise ValueError(f"Refusing to replace unmanaged {rules}")
    markdown = (HEADER + "".join(f"\n## `{glob}`\n\n{body}\n" for glob, body in blocks)).encode()
    changes = {}
    if (updated := coderabbit(source, blocks)) != source:
        changes[rabbit] = updated
    if markdown != existing:
        changes[rules] = markdown
    if args.check and changes:
        raise ValueError("Stale review instructions in " + ", ".join(map(str, changes)))
    for path, data in changes.items():
        path.parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            staged = Path(tmp) / path.name
            staged.write_bytes(data)
            staged.replace(path)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as error:
        sys.exit(str(error))
