#!/usr/bin/env python3
"""
Draw a ruler behind a 3D model, to find the top of the character's head.

Saves one picture of the model from the front and the character's left, with a
line at every 1% of its full height. The percentage at the top of the head is
the --head-top value for prepare_mini.py. The model is not changed. Needs
Blender.
"""

import argparse
import sys
from pathlib import Path

from run_blender import run


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    parser.add_argument("model", help="the generated model (.stl, .glb, .gltf, or .obj)")
    parser.add_argument("output", help="where to save the ruler .png")
    parser.add_argument("--turn", type=float, default=0,
                        help="degrees to turn the model counterclockwise, seen from "
                             "above, so the left half shows the front")
    parser.add_argument("--force", action="store_true",
                        help="replace the picture if it exists")
    parser.add_argument("--blender", help="path to Blender, if it isn't found")
    args = parser.parse_args()

    model, output = Path(args.model).resolve(), Path(args.output).resolve()
    if not model.is_file():
        sys.exit(f"ERROR: {model} does not exist.")
    if output.suffix.lower() != ".png":
        sys.exit("ERROR: The output file must end in .png")
    if output.exists() and not args.force:
        sys.exit(f"ERROR: {output} already exists. Use another name, or add --force.")
    output.parent.mkdir(parents=True, exist_ok=True)

    print("\n".join(run({
        "action": "ruler", "model": str(model), "output": str(output),
        "turn": args.turn,
    }, args.blender)))


if __name__ == "__main__":
    main()
