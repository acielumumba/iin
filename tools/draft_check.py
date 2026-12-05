#!/usr/bin/env python3
"""
Draft checker: flags AI-sounding phrases and banned patterns in a text file.

Usage:
    python3 tools/draft_check.py path/to/draft.txt

It prints every flagged line with its line number, plus a word count
and a count of em dashes. It never changes your file.
"""

import re
import sys

# Openers that must never start exported content (from the banned-words rule).
BANNED_OPENERS = [
    "Certainly",
    "Great question",
    "Of course",
    "Here is your",
    "As an AI",
    "Let me break this down",
    "Let's dive in",
    "Let's unpack this",
    "So here's the thing",
    "In today's",
    "In a world where",
]

# Words to cut anywhere in the text.
BANNED_WORDS = ["architecture", "landscape", "ecosystem", "unpack", "delve"]

# Patterns that read as generated. Each entry is (label, regex).
BANNED_PATTERNS = [
    ("'That is not X, it is Y' construction",
     re.compile(r"\b(this|that) is not\b[^.]{0,60}, (this |that )?it is\b", re.I)),
    ("'This is not X, this is Y' construction",
     re.compile(r"\bthis is not\b[^.]{0,60}, this is\b", re.I)),
    ("'Because what happened' fragment",
     re.compile(r"\bbecause what happened\b", re.I)),
    ("'And almost nobody' fragment",
     re.compile(r"\band almost nobody\b", re.I)),
    ("'Here is' used as a lazy opener",
     re.compile(r"^\s*here is\b", re.I)),
]


def check(text):
    """Return a list of (line_number, problem) tuples."""
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()

        for opener in BANNED_OPENERS:
            if stripped.lower().startswith(opener.lower()):
                problems.append((number, f"Banned opener: '{opener}'"))

        for word in BANNED_WORDS:
            if re.search(rf"\b{word}\w*\b", line, re.I):
                problems.append((number, f"Banned word: '{word}'"))

        for label, pattern in BANNED_PATTERNS:
            if pattern.search(line):
                problems.append((number, label))

        if "—" in line:  # the em dash character
            problems.append((number, "Em dash found (cut or replace with a comma or full stop)"))

    return problems


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 tools/draft_check.py path/to/draft.txt")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        text = f.read()

    problems = check(text)
    words = len(text.split())
    dashes = text.count("—")

    print(f"File: {path}")
    print(f"Words: {words}  |  Em dashes: {dashes}")
    print()

    if not problems:
        print("Clean. No banned patterns found.")
        return

    print(f"Found {len(problems)} issue(s):")
    for number, problem in problems:
        print(f"  Line {number}: {problem}")


if __name__ == "__main__":
    main()
