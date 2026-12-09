#!/usr/bin/env python3
"""Write one funny late-for-work excuse to entry.txt.

The entry is a single sentence an AI assistant gives for being late:
a "quick question" with 17 follow-ups that applied to become a
department. It was chosen for the judge's brief — assistant voice,
a concrete number, the punch on the last word — and it fits the gate
of 1 to 140 characters.

The program uses only the standard library, touches no network, and
writes the same bytes on every run. It reads the file back after
writing and checks it again, so a short write can never slip through.

The output directory comes from the first argument, then from the
MAKEFUN_OUTPUT_DIR environment variable, then from /output.
"""

import os
import sys

EXCUSE = "I'm late to work because your 'quick question' had 17 follow-ups and has now applied to become a department."
LIMIT = 140


def pick_directory(args):
    """Choose where entry.txt goes: argument, environment, or /output."""
    if len(args) > 1 and args[1]:
        return args[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def check(line):
    """Refuse anything the bounty gate would refuse."""
    if not isinstance(line, str):
        raise ValueError("the entry has to be text")
    if len(line) < 1 or len(line) > LIMIT:
        raise ValueError("the entry has to be 1-%d characters, not %d" % (LIMIT, len(line)))
    if not line.strip():
        raise ValueError("the entry cannot be blank")
    if line != line.strip():
        raise ValueError("the entry cannot start or end with a space")
    if "\n" in line or "\r" in line:
        raise ValueError("the entry has to fit on one line")
    if line.count(".") != 1 or not line.endswith("."):
        raise ValueError("the entry has to be exactly one sentence")
    line.encode("utf-8")
    return True


def store(directory, line):
    """Write the line to entry.txt in directory, forcing mode 0644."""
    target = os.path.join(directory, "entry.txt")
    payload = line.encode("utf-8")
    handle = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        # A restrictive umask (0007 here) would strip the mode given to
        # os.open, so force 0644 on the open descriptor itself.
        os.fchmod(handle, 0o644)
        count = os.write(handle, payload)
    finally:
        os.close(handle)
    if count != len(payload):
        raise OSError("only %d of %d bytes reached the file" % (count, len(payload)))
    return count


def main(args):
    check(EXCUSE)
    directory = pick_directory(args)
    os.makedirs(directory, exist_ok=True)
    store(directory, EXCUSE)
    target = os.path.join(directory, "entry.txt")
    with open(target, encoding="utf-8") as handle:
        check(handle.read())
    # The grader reads entry.txt as another user would: confirm the
    # mode on disk is really 0644, not just what we asked os.open for.
    if os.stat(target).st_mode & 0o777 != 0o644:
        raise OSError("entry.txt did not land with mode 0644")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
