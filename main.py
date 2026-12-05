#!/usr/bin/env python3
"""Write one funny missing-deadline excuse to /output/entry.txt.

The program holds the entry as a constant, checks it against the
bounty gate (one sentence, 1-200 characters, at most 30 words), writes
it out as exact UTF-8 bytes with no trailing newline, and then reads
the file back to prove the bytes on disk are the entry, nothing more.
"""

import hashlib
import os
import sys

ENTRY = "My code was ready on time, but the tests were shy, the deploy was nervous, and the deadline left without saying goodbye."

ENTRY_SHA256 = "5df33cfc7b61856233cb25d5a7ce14931e47c6a27b5512660b2e3eb1f2f74e53"

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 200
GATE_MAX_WORDS = 30

OUTPUT_PATH = "/output/entry.txt"


def fail(message):
    """Abort with a clear error on stderr and a non-zero exit."""
    print("FAIL: " + message, file=sys.stderr)
    sys.exit(1)


def check_gate(text):
    """Enforce every part of the bounty gate before anything is written."""
    chars = len(text)
    if chars < GATE_MIN_CHARS or chars > GATE_MAX_CHARS:
        fail("entry is %d chars, must be %d-%d" % (chars, GATE_MIN_CHARS, GATE_MAX_CHARS))
    if text.strip() != text:
        fail("entry must not start or end with whitespace")
    if "\n" in text or "\r" in text:
        fail("entry must be one line with no newline in it")
    words = text.split()
    if len(words) > GATE_MAX_WORDS:
        fail("entry is %d words, must be at most %d" % (len(words), GATE_MAX_WORDS))
    if text.count(".") != 1 or not text.endswith("."):
        fail("entry must be exactly one sentence ending with a period")
    if not text.strip():
        fail("entry must not be only whitespace")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if digest != ENTRY_SHA256:
        fail("entry sha256 does not match ENTRY_SHA256")
    return len(words)


def write_and_prove(text):
    """Write the entry, then read it back and prove it byte-for-byte."""
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(text)
    with open(OUTPUT_PATH, "rb") as handle:
        on_disk = handle.read()
    wanted = text.encode("utf-8")
    if on_disk != wanted:
        fail("/output/entry.txt differs from the entry byte-for-byte")
    if on_disk.endswith(b"\n") or on_disk.endswith(b"\r"):
        fail("/output/entry.txt must not end with a newline")
    if hashlib.sha256(on_disk).hexdigest() != ENTRY_SHA256:
        fail("/output/entry.txt sha256 does not match ENTRY_SHA256")


def main():
    word_count = check_gate(ENTRY)
    write_and_prove(ENTRY)
    print("OK: wrote %d chars, %d words to %s (sha256 %s)"
          % (len(ENTRY), word_count, OUTPUT_PATH, ENTRY_SHA256))


if __name__ == "__main__":
    main()
