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
"""

import os

ENTRY = "fix: Friday's deploy passed every test except the one where users show up on Monday"


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)


if __name__ == "__main__":
    main()
