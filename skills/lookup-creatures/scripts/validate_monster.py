#!/usr/bin/env python3
"""
Check that the stat blocks in a campaign monster file can be found by lookups.

Prints PASS, or a list of problems to fix.
"""

import argparse
import sys
from pathlib import Path

from stat_block import find_blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    parser.add_argument("file", help="Markdown file with one or more stat blocks")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        print(f"File not found: {path}")
        return 2
    blocks = find_blocks(path.read_text(encoding="utf-8"))
    if not blocks:
        print(f"FAIL: {path} has no CR line like '- **CR** 1/4 (XP 50; PB +2)'")
        return 1

    failed = False
    for name, creature, problems in blocks:
        for problem in problems:
            failed = True
            print(f"FAIL: {name or 'A stat block'} {problem}")
        if creature and not creature["environments"]:
            print(f"NOTE: {name} has no **Environments** line, so searches by environment skip it")
    if not failed:
        print(f"PASS: {', '.join(name for name, _, _ in blocks)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
