"""Find Blender and run blender_mini.py in it. Used by the other scripts here."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BLENDER_SCRIPT = Path(__file__).resolve().parent / "blender_mini.py"


def find_blender(given):
    if given:
        return given
    candidates = [
        os.environ.get("BLENDER"),
        shutil.which("blender"),
        "/Applications/Blender.app/Contents/MacOS/Blender",
        str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender"),
    ]
    windows = Path(os.environ.get("ProgramFiles", "C:/Program Files"))
    candidates += sorted(
        map(str, windows.glob("Blender Foundation/*/blender.exe")), reverse=True
    )
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    sys.exit(
        "ERROR: Blender was not found. Install it from blender.org, "
        "or pass its location with --blender."
    )


def run(job, blender):
    """Run one job. Returns the lines blender_mini.py reported."""
    with tempfile.TemporaryDirectory() as folder:
        job["temp"] = str(Path(folder) / "tile.png")
        result = subprocess.run(
            [find_blender(blender), "--background", "--factory-startup",
             "--python", str(BLENDER_SCRIPT), "--", json.dumps(job)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
    lines = [l[5:] for l in result.stdout.splitlines() if l.startswith("MINI ")]
    if "DONE" not in lines:
        print("\n".join(lines) or result.stdout[-3000:])
        sys.exit("ERROR: Blender did not finish.")
    lines.remove("DONE")
    return lines
