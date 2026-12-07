#!/usr/bin/env python3
"""Verify commit messages follow the MicroPython convention.

Subject: "<area>: Imperative summary." (at most 72 characters), blank second
line, body lines of at most 75 characters, and a final Signed-off-by line.
Commits authored by bots are skipped.

Usage: verify_git_log.py <git-log-args>   e.g. origin/main..HEAD
"""

import re
import subprocess
import sys

SUBJECT = re.compile(r"^[^!]+: [A-Z]+.+ .+\.$")
IGNORED_PREFIXES = ("squash!", "fixup!", "amend!", "WIP")
EXEMPT_FROM_LENGTH = ("Co-authored-by: ", "Signed-off-by: ")
FILE_EXTENSIONS = (".c", ".h", ".cpp", ".py", ".js", ".rst", ".md")


def commits(git_args):
    fmt = "%h%x1f%an%x1f%ae%x1f%B%x1e"
    out = subprocess.run(
        ["git", "log", "--no-merges", "--pretty=format:" + fmt, *git_args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    for record in out.split("\x1e"):
        record = record.strip("\n")
        if record:
            sha, name, email, body = record.split("\x1f", 3)
            yield sha, name, email, body.rstrip("\n").split("\n")


def check_commit(name, email, lines):
    errors = []
    subject = lines[0]

    if "noreply" in email:
        errors.append("Unwanted email address: " + email)
    if not SUBJECT.match(subject):
        errors.append('Subject must match "area: Capitalised summary." : ' + subject)
    if len(subject) > 72:
        errors.append("Subject must be 72 or fewer characters: " + subject)

    prefix = subject.split(": ")[0]
    if prefix.startswith((".", "/")) or prefix.endswith("/"):
        errors.append('Subject prefix cannot begin or end with "." or "/"')
    if prefix.endswith(FILE_EXTENSIONS):
        errors.append("Subject prefix cannot end with a file extension")

    if len(lines) > 1 and lines[1]:
        errors.append("Second message line must be empty: " + lines[1])
    for line in lines[2:]:
        if len(line) >= 76 and "://" not in line and not line.startswith(EXEMPT_FROM_LENGTH):
            errors.append("Message lines should be 75 or fewer characters: " + line)

    if not lines[-1].startswith("Signed-off-by: ") or "@" not in lines[-1]:
        errors.append('Message must be signed off. Use "git commit -s".')
    return errors


def main():
    failed = False
    count = 0
    for sha, name, email, lines in commits(sys.argv[1:]):
        if name.endswith("[bot]") or lines[0].startswith(IGNORED_PREFIXES):
            continue
        count += 1
        for error in check_commit(name, email, lines):
            print(f"error: commit {sha}: {error}")
            failed = True

    if failed:
        print("See https://github.com/micropython/micropython/blob/master/CODECONVENTIONS.md")
        sys.exit(1)
    print(f"ok: {count} commit(s) checked")


if __name__ == "__main__":
    main()
