"""Fail when any commit message credits an AI tool as an author.

The repository has one author. Claude Code adds a Co-Authored-By trailer and a
"Generated with Claude Code" line by default, and GitHub then lists the tool as a
contributor. This check runs in CI over the whole history.

Usage:  python -I tools/check_attribution.py [repo-dir]
"""
import re
import subprocess
import sys

PATTERNS = [
    re.compile(r"^co-authored-by:.*(claude|anthropic)", re.I),
    re.compile(r"noreply@anthropic\.com", re.I),
    re.compile(r"generated with \[?claude code", re.I),
]


def find_attribution(message):
    """Return the lines of a commit message that credit an AI tool."""
    return [line.strip() for line in message.splitlines()
            if any(p.search(line.strip()) for p in PATTERNS)]


def main(repo="."):
    log = subprocess.run(["git", "-C", repo, "log", "--format=%h%x1f%B%x1e"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    bad = 0
    for record in filter(str.strip, log.split("\x1e")):
        sha, _, message = record.strip().partition("\x1f")
        for line in find_attribution(message):
            print(f"{sha}: {line}")
            bad += 1
    print(f"{bad} attribution line(s) found" if bad else "no AI attribution in commit messages")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
