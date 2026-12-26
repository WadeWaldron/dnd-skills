#!/usr/bin/env python3
"""
Turn a generated 3D model into a print-ready STL, and check it.

Joins the surface, lowers the face count, scales the model so the
character is a height in millimeters, stands it on the floor, and saves an STL. Also saves one picture
showing it from six sides, and reports its size, thin spots, and problems.

Prints PASS when the model is one solid piece with no holes. Needs Blender.
"""

import argparse
import sys
from pathlib import Path

from run_blender import run


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    parser.add_argument("model", help="the generated model (.stl, .glb, .gltf, or .obj)")
    parser.add_argument("output", help="where to save the print-ready .stl")
    parser.add_argument("--height", type=float, required=True,
                        help="the character's height in mm, from the floor to the top "
                             "of the head, not counting a hat or a raised weapon")
    parser.add_argument("--head-top", type=float, required=True,
                        help="where the top of the head is, as a percentage of the "
                             "model's full height, read from measure_mini.py")
    parser.add_argument("--turn", type=float, default=0,
                        help="degrees to turn the model counterclockwise, seen from "
                             "above, so the front view shows the front")
    parser.add_argument("--faces", type=int, default=600000,
                        help="most faces to keep (default: 600000)")
    parser.add_argument("--min-thickness", type=float, default=0.4,
                        help="report parts thinner than this many mm (default: 0.4)")
    parser.add_argument("--views", help="where to save the picture of the model "
                                        "(default: next to the STL)")
    parser.add_argument("--force", action="store_true",
                        help="replace the output files if they exist")
    parser.add_argument("--blender", help="path to Blender, if it isn't found")
    args = parser.parse_args()

    model = Path(args.model).resolve()
    output = Path(args.output).resolve()
    views = Path(args.views).resolve() if args.views else \
        output.with_name(output.stem + "_Views.png")
    if not model.is_file():
        sys.exit(f"ERROR: {model} does not exist.")
    if output.suffix.lower() != ".stl":
        sys.exit("ERROR: The output file must end in .stl")
    if output == model:
        sys.exit("ERROR: The output would replace the generated model. Use another name.")
    if args.height <= 0 or args.faces <= 0:
        sys.exit("ERROR: --height and --faces must be more than 0.")
    if not 0 < args.head_top <= 100:
        sys.exit("ERROR: --head-top must be more than 0 and at most 100.")
    for path in (output, views):
        if path.exists() and not args.force:
            sys.exit(f"ERROR: {path} already exists. Use another name, or add --force.")
        path.parent.mkdir(parents=True, exist_ok=True)

    lines = run({
        "action": "prepare", "model": str(model), "output": str(output),
        "views": str(views), "height": args.height,
        "head_top": args.head_top, "turn": args.turn,
        "faces": args.faces, "min_thickness": args.min_thickness,
    }, args.blender)
    print("\n".join(lines))
    if any(line.startswith("PROBLEM") for line in lines):
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
