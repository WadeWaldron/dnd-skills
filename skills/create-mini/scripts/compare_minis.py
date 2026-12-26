#!/usr/bin/env python3
"""
Compare two versions of a mini side by side.

Saves one picture with the first model on the left and the second on the right,
seen from four sides, and reports the size and thin spots of each. The models
are not changed. Needs Blender.
"""

import argparse
import sys
from pathlib import Path

from run_blender import run


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    parser.add_argument("first", help="the first model")
    parser.add_argument("second", help="the second model")
    parser.add_argument("output", help="where to save the comparison .png")
    parser.add_argument("--min-thickness", type=float, default=0.4,
                        help="report parts thinner than this many mm (default: 0.4)")
    parser.add_argument("--blender", help="path to Blender, if it isn't found")
    args = parser.parse_args()

    first, second = Path(args.first).resolve(), Path(args.second).resolve()
    output = Path(args.output).resolve()
    for path in (first, second):
        if not path.is_file():
            sys.exit(f"ERROR: {path} does not exist.")
    if output.suffix.lower() != ".png":
        sys.exit("ERROR: The output file must end in .png")
    output.parent.mkdir(parents=True, exist_ok=True)

    print("\n".join(run({
        "action": "compare", "first": str(first), "second": str(second),
        "output": str(output), "min_thickness": args.min_thickness,
    }, args.blender)))


if __name__ == "__main__":
    main()
