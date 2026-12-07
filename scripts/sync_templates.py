#!/usr/bin/env python3
"""Render template files into a target repository.

Only files missing in the target are created; existing files are never touched.
Placeholders use the form {{KEY}}. Values come from a TOML file in the target
repository (default: .template-values.toml).
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")
# Created only with --fresh, since they need many repo-specific values.
FRESH_ONLY = {"README.md"}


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
    parser.add_argument("--check", action="store_true", help="report missing files and write nothing")
    parser.add_argument("--fresh", action="store_true", help="also create fresh-only files (README.md)")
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
        if not src.is_file() or (args.target / rel).exists():
            continue
        if rel.as_posix() in FRESH_ONLY and not args.fresh:
            continue
        outputs[rel] = render(src.read_text(encoding="utf-8"), values, rel.as_posix(), errors)

    if errors:
        sys.exit("error:\n  " + "\n  ".join(dict.fromkeys(errors)))

    changed = []
    for rel, content in outputs.items():
        dest = args.target / rel
        changed.append(rel.as_posix())
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

    for name in changed:
        print(f"{'missing' if args.check else 'created'}: {name}")
    if args.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
