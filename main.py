#!/usr/bin/env python3
"""The Monday Morning Commit Message.

Writes one funny single-sentence git commit message explaining why
production broke on Monday morning to /output/entry.txt.

The line: Friday's deploy passed every test — except the one where real
users show up on Monday. The joke is the reversal: the tests were green
all weekend because nobody was actually using prod, and Monday's first
real traffic was the test that mattered.

Deterministic: writes the same bytes on every run. Standard library only.
No network, no secrets, no reading from anywhere else.

Revision: the write is now guarded end to end. The entry is validated
against the competition gate (1-200 chars, not only whitespace, UTF-8)
before anything is written, the file is published atomically via a temp
file in the same directory plus os.replace (a crash mid-write can never
leave a half-written entry.txt behind), and the written bytes are read
back and compared to the entry before the program exits successfully.
"""

import os
import sys
import tempfile

ENTRY = "fix: Friday's deploy passed every test except the one where users show up on Monday"

OUTPUT_DIR = "/output"
OUTPUT_PATH = "/output/entry.txt"

# The sealed gate: /output/entry.txt must be UTF-8 text of 1 to 200
# characters, not only white space. Fail loudly instead of writing an
# entry the gate would refuse.
MIN_LEN = 1
MAX_LEN = 200


def validate(entry: str) -> bytes:
    """Encode the entry and check it against the gate; return its bytes."""
    try:
        data = entry.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise SystemExit(f"error: entry is not valid UTF-8: {exc}") from exc
    if not MIN_LEN <= len(entry) <= MAX_LEN:
        raise SystemExit(
            f"error: entry is {len(entry)} chars, gate requires "
            f"{MIN_LEN}-{MAX_LEN}"
        )
    if not entry.strip():
        raise SystemExit("error: entry is only white space, gate requires text")
    return data


def main() -> None:
    data = validate(ENTRY)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    tmp_path = None
    try:
        fd, tmp_path = tempfile.mkstemp(
            dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        except BaseException:
            # Never leave a half-written temp file behind on failure.
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            tmp_path = None
            raise
        os.replace(tmp_path, OUTPUT_PATH)
        tmp_path = None
        # Make the rename durable, then prove the published bytes are
        # exactly the entry (byte-identical, no trailing newline).
        dir_fd = os.open(OUTPUT_DIR, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
        with open(OUTPUT_PATH, "rb") as f:
            written = f.read()
        if written != data:
            raise SystemExit(
                f"error: verification failed: /output/entry.txt holds "
                f"{len(written)} bytes, expected {len(data)}"
            )
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()
