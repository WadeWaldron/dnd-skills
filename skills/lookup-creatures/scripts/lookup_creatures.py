#!/usr/bin/env python3
"""
Look up creatures by XP, type, size, and environment, or by name.

Searches the SRD monsters in monsters.json and the stat blocks in the campaign's
Monsters folder. A campaign creature replaces an SRD creature with the same name.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from stat_block import cr_text, find_blocks, format_creature

MONSTERS = Path(__file__).resolve().parent.parent / "assets" / "monsters.json"
SAME_ENVIRONMENT = {
    "hill": "hills", "mountain": "mountains", "ruins": "ruin", "caves": "caverns",
    "cave": "caverns", "cavern": "caverns", "ocean": "underwater", "lake": "water",
    "ice": "arctic", "volcano": "mountains",
}


def load_campaign(folder):
    """Read the stat blocks in a Monsters folder. Returns creatures and warnings."""
    creatures, warnings = [], []
    for path in sorted(folder.rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for name, creature, problems in find_blocks(text):
            for problem in problems:
                warnings.append(f"{path}: {name or 'a stat block'} {problem}")
            if creature:
                creature["source"] = "Campaign"
                creatures.append(creature)
    return creatures, warnings


def split(value):
    return [part.strip().lower() for part in value.split(",") if part.strip()] if value else []


def environment(name):
    return SAME_ENVIRONMENT.get(name.lower(), name.lower())


def search(creatures, args):
    """Find the creatures that match every filter, closest to the target XP first."""
    sizes, types, subtypes = split(args.sizes), split(args.types), split(args.subtypes)
    groups = {g.rstrip("s") for g in split(args.groups)}
    environments = {environment(e) for e in split(args.environments)}

    def matches(c):
        if args.target_xp is not None:
            if abs(c["xp"] - args.target_xp) > args.target_xp * args.tolerance / 100:
                return False
        return (
            (not sizes or set(c["size"].lower().split(" or ")) & set(sizes))
            and (not types or c["type"].lower() in types)
            and (not subtypes or set(split(c["subtype"])) & set(subtypes))
            and (not groups or c["group"].lower().rstrip("s") in groups)
            and (not environments or {environment(e) for e in c["environments"]} & environments)
        )

    target = args.target_xp or 0
    found = sorted(filter(matches, creatures), key=lambda c: abs(c["xp"] - target))
    return found[:args.max_results]


def by_name(creatures, names):
    """Find creatures by exact name. Returns them, and a note for each name not found."""
    known = {c["name"].lower(): c for c in creatures}
    found, notes = [], []
    for name in names:
        if name in known:
            found.append(known[name])
            continue
        # Prefer whole words, so "goblin" doesn't suggest a hobgoblin.
        close = [c["name"] for c in creatures
                 if re.search(rf"\b{re.escape(name)}\b", c["name"].lower())]
        close = close or [c["name"] for c in creatures if name in c["name"].lower()]
        notes.append(f"'{name}' was not found" +
                     (f". Similar names: {', '.join(close[:10])}" if close else ""))
    return found, notes


def print_summary(creatures):
    """Print a compact table of creatures."""
    print(f"{'Name':<28} | {'CR':<4} | {'XP':<6} | {'Type':<26} | {'Size':<15} | Source")
    print("-" * 97)
    for c in creatures:
        kind = c["type"] + (f" ({c['subtype']})" if c["subtype"] else "")
        print(f"{c['name']:<28} | {cr_text(c['cr']):<4} | {c['xp']:<6} | {kind:<26} | "
              f"{c['size']:<15} | {c['source']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    parser.add_argument("--target-xp", type=int, help="target XP value")
    parser.add_argument("--tolerance", type=int, default=20,
                        help="how far from the target XP to look, in percent (default: 20)")
    parser.add_argument("--max-results", type=int, default=10,
                        help="most results to list (default: 10)")
    parser.add_argument("--sizes", help="comma-separated sizes")
    parser.add_argument("--types", help="comma-separated creature types")
    parser.add_argument("--subtypes", help="comma-separated subtypes, such as Goblinoid")
    parser.add_argument("--groups", help="comma-separated groups, such as Black Dragons")
    parser.add_argument("--environments", help="comma-separated environments")
    parser.add_argument("--names", help="comma-separated exact names to find")
    parser.add_argument("--full", action="store_true",
                        help="print full stat blocks instead of a summary")
    parser.add_argument("--campaign", help="the campaign folder, which holds the Monsters "
                                           "folder (default: the working directory)")
    args = parser.parse_args()

    data = json.loads(MONSTERS.read_text(encoding="utf-8"))
    folder = Path(args.campaign or ".") / "Monsters"
    campaign, warnings = [], []
    if folder.is_dir():
        campaign, warnings = load_campaign(folder)
    elif args.campaign:
        sys.exit(f"ERROR: {folder} does not exist.")

    combined = {c["name"].lower(): dict(c, source="SRD") for c in data["creatures"]}
    combined.update({c["name"].lower(): c for c in campaign})
    creatures = list(combined.values())

    notes = []
    if args.names:
        results, notes = by_name(creatures, split(args.names))
    else:
        results = search(creatures, args)

    if results and args.full:
        print("\n\n".join(c.get("text") or format_creature(c) for c in results))
    elif results:
        print_summary(results)
    elif not notes:
        print("No creatures found matching those criteria.")
    for note in notes:
        print(f"NOTE: {note}")
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)


if __name__ == "__main__":
    main()
