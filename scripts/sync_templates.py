#!/usr/bin/env python3
"""Render template files into a target repository.

Files missing in the target are created. Existing files are never touched unless
they are named with --update, in which case they are overwritten when they differ
from the rendered template. Files named with --ignore are never created or
changed.
Placeholders use the form {{KEY}}. REPO_URL defaults to the GitHub repository the
script runs in. Other values come from an optional TOML file in the target
repository (default: .template-values.toml) and override the defaults. A
placeholder without a value is an error.
"""

import argparse
import os
import re
import sys
import tomllib
from pathlib import Path, PurePosixPath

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


def load_values(path):
    values = {}
    server = os.environ.get("GITHUB_SERVER_URL")
    repository = os.environ.get("GITHUB_REPOSITORY")
    if server and repository:
        values["REPO_URL"] = f"{server}/{repository}"
    if path.is_file():
        with path.open("rb") as f:
            values.update(tomllib.load(f))
    return values


def template_names(raw_names, templates, option):
    """Normalize file names given to an option and check each is a template file.

    Each value may hold several names, one per line.
    """
    names = set()
    errors = []
    for raw in (line for value in raw_names for line in value.splitlines()):
        raw = raw.strip()
        if not raw:
            continue
        path = PurePosixPath(raw)
        if path.is_absolute() or ".." in path.parts or not (templates / path).is_file():
            errors.append(f"{option}: not a template file: {raw}")
        else:
            names.add(path.as_posix())
    if errors:
        sys.exit("error:\n  " + "\n  ".join(errors))
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", required=True, type=Path, help="template directory")
    parser.add_argument("--target", required=True, type=Path, help="target repository root")
    parser.add_argument("--values", default=".template-values.toml", help="optional values file, relative to --target")
    parser.add_argument("--check", action="store_true", help="report missing and outdated files and write nothing")
    parser.add_argument("--fresh", action="store_true", help="also create fresh-only files (README.md)")
    parser.add_argument(
        "--update",
        nargs="+",
        action="extend",
        default=[],
        metavar="FILE",
        help="template files to overwrite in the target when they differ",
    )
    parser.add_argument(
        "--ignore",
        nargs="+",
        action="extend",
        default=[],
        metavar="FILE",
        help="template files to never create or change in the target",
    )
    args = parser.parse_args()
    update = template_names(args.update, args.templates, "--update")
    ignore = template_names(args.ignore, args.templates, "--ignore")
    both = sorted(update & ignore)
    if both:
        sys.exit("error: named in both --update and --ignore: " + ", ".join(both))

    values = load_values(args.target / args.values)

    errors = []
    outputs = {}
    for src in sorted(args.templates.rglob("*")):
        rel = src.relative_to(args.templates)
        name = rel.as_posix()
        exists = (args.target / rel).exists()
        if not src.is_file() or name in ignore or (exists and name not in update):
            continue
        if name in FRESH_ONLY and not args.fresh and not exists:
            continue
        content = render(src.read_text(encoding="utf-8"), values, name, errors)
        if exists and (args.target / rel).read_text(encoding="utf-8") == content:
            continue
        outputs[rel] = (content, exists)

    if errors:
        sys.exit("error:\n  " + "\n  ".join(dict.fromkeys(errors)))

    for rel, (content, exists) in outputs.items():
        dest = args.target / rel
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        if args.check:
            state = "outdated" if exists else "missing"
        else:
            state = "updated" if exists else "created"
        print(f"{state}: {rel.as_posix()}")
    if args.check and outputs:
        sys.exit(1)


if __name__ == "__main__":
    main()
