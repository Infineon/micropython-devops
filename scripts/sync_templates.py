#!/usr/bin/env python3
"""Render template files into a target repository.

Placeholders use the form {{KEY}}. Values come from a TOML file in the target
repository (default: .template-values.toml).
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")
# Written only with --seed and only if missing; never overwritten afterwards.
SEED_ONLY = {"README.md"}


def render(text, values, name, errors):
    def substitute(match):
        key = match.group(1)
        if key not in values:
            errors.append(f"{name}: no value for placeholder {key}")
            return match.group(0)
        return str(values[key])

    return PLACEHOLDER.sub(substitute, text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", required=True, type=Path, help="template directory")
    parser.add_argument("--target", required=True, type=Path, help="target repository root")
    parser.add_argument("--values", default=".template-values.toml", help="values file, relative to --target")
    parser.add_argument("--check", action="store_true", help="report drift and write nothing")
    parser.add_argument("--seed", action="store_true", help="also create seed-only files that are missing")
    args = parser.parse_args()

    values_path = args.target / args.values
    if not values_path.is_file():
        sys.exit(f"error: values file not found: {values_path}")
    with values_path.open("rb") as f:
        values = tomllib.load(f)

    errors = []
    outputs = {}
    for src in sorted(args.templates.rglob("*")):
        rel = src.relative_to(args.templates)
        if not src.is_file():
            continue
        if rel.as_posix() in SEED_ONLY and (not args.seed or (args.target / rel).exists()):
            continue
        outputs[rel] = render(src.read_text(encoding="utf-8"), values, rel.as_posix(), errors)

    if errors:
        sys.exit("error:\n  " + "\n  ".join(dict.fromkeys(errors)))

    changed = []
    for rel, content in outputs.items():
        dest = args.target / rel
        if dest.is_file() and dest.read_text(encoding="utf-8") == content:
            continue
        changed.append(rel.as_posix())
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

    for name in changed:
        print(f"{'out of date' if args.check else 'updated'}: {name}")
    if args.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
