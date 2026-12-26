"""Write and read stat blocks in the 2024 layout. Used by the other scripts here."""

import re
from fractions import Fraction

ABILITIES = ["str", "dex", "con", "int", "wis", "cha"]
SECTIONS = [
    ("traits", "Traits"), ("actions", "Actions"), ("bonus_actions", "Bonus Actions"),
    ("reactions", "Reactions"), ("legendary_actions", "Legendary Actions"),
]
DETAILS = [
    ("skills", "Skills"), ("vulnerabilities", "Vulnerabilities"),
    ("resistances", "Resistances"), ("immunities", "Immunities"), ("gear", "Gear"),
    ("senses", "Senses"), ("languages", "Languages"), ("challenge", "CR"),
]
TYPES = ("Aberration|Beast|Celestial|Construct|Dragon|Elemental|Fey|Fiend|Giant|Humanoid|"
         "Monstrosity|Ooze|Plant|Undead")
SIZES = "Tiny|Small|Medium|Large|Huge|Gargantuan"

HEADING = re.compile(r"^(#+)\s+(.*?)\s*#*\s*$")
TYPE_LINE = re.compile(
    rf"^\*({SIZES})((?: or (?:{SIZES}))*) (?:Swarm of (?:{SIZES}) )?({TYPES})s?"
    rf"(?: \((.+?)\))?, (.+?)\*$", re.IGNORECASE)
CHALLENGE = re.compile(
    r"^\s*(?:[-*]\s+)?\*\*CR\*\*\s+(\d+(?:/\d+)?)\s+"
    r"\(XP ([\d,]+)(?:, or [\d,]+ in lair)?; PB \+(\d+)\)", re.IGNORECASE)

def cr_text(cr):
    """Show a challenge rating the way stat blocks do, such as 1/4."""
    return str(Fraction(cr))


def proficiency_bonus(cr):
    return 2 + max(0, -(-Fraction(cr) // 4) - 1)


def format_creature(creature):
    """Format a creature from monsters.json as a Markdown stat block."""
    lines = [f"# {creature['name']}", "", f"*{creature['type_line']}*", ""]
    for key, label in [("ac", "AC"), ("initiative", "Initiative"), ("hp", "HP"),
                       ("speed", "Speed")]:
        lines.append(f"- **{label}** {creature[key]}")

    abilities = [creature["abilities"][name] for name in ABILITIES]
    rows = [
        [""] + [name.upper() for name in ABILITIES],
        None,
        ["Score"] + [str(a["score"]) for a in abilities],
        ["Mod"] + [f"{a['mod']:+d}" for a in abilities],
        ["Save"] + [f"{a['save']:+d}" for a in abilities],
    ]
    lines.append("")
    for row in rows:
        cells = [c.ljust(5 if i == 0 else 3) for i, c in enumerate(row)] if row else \
            ["-----"] + ["---"] * 6
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")

    for key, label in DETAILS:
        if creature.get(key):
            lines.append(f"- **{label}** {creature[key]}")
    if creature.get("environments"):
        lines.append(f"- **Environments** {', '.join(creature['environments'])}")
    lines.append("")

    for key, label in SECTIONS:
        if not creature.get(key):
            continue
        lines += [f"## {label}", ""]
        if key == "legendary_actions" and creature.get("legendary_intro"):
            lines += [creature["legendary_intro"], ""]
        for entry in creature[key]:
            text = entry["desc"].replace("\n", "\n\n")
            lines += [f"***{entry['name']}.*** {text}", ""]
    return "\n".join(lines)


def field(text, label):
    """The value after a bold label, such as **AC**, or an empty string."""
    match = re.search(rf"\*\*{re.escape(label)}\*\*:?[ \t]+(.+?)\s*$", text, re.MULTILINE)
    return match.group(1) if match else ""


def table_row(text, label):
    match = re.search(rf"^\|\s*{label}\s*\|(.+)\|\s*$", text, re.MULTILINE | re.IGNORECASE)
    cells = [c.strip() for c in match.group(1).split("|")] if match else []
    return [int(c) for c in cells] if len(cells) == 6 and all(
        re.fullmatch(r"[+-]?\d+", c) for c in cells) else None


def read_block(name, text):
    """Read one Markdown stat block. Returns the creature and a list of problems."""
    problems = []
    lines = text.splitlines()
    challenge = next(m for m in map(CHALLENGE.match, lines) if m)
    cr = Fraction(challenge.group(1))
    creature = {
        "name": name, "cr": float(cr), "xp": int(challenge.group(2).replace(",", "")),
        "type": "", "subtype": "", "size": "", "group": "", "text": text.strip() + "\n",
        "environments": [e.strip() for e in field(text, "Environments").split(",") if e.strip()],
    }
    kind = next((m for m in (TYPE_LINE.match(l.strip()) for l in lines) if m), None)
    if kind:
        creature.update(size=kind.group(1) + kind.group(2), type=kind.group(3).title(),
                        subtype=kind.group(4) or "")
    else:
        problems.append("needs a type line like '*Small Fey (Goblinoid), Chaotic Neutral*'")

    if int(challenge.group(3)) != proficiency_bonus(cr):
        problems.append(f"PB should be +{proficiency_bonus(cr)} for CR {cr}")
    for label in ("AC", "Initiative", "HP", "Speed"):
        if not field(text, label):
            problems.append(f"is missing **{label}**")
    scores, mods = table_row(text, "Score"), table_row(text, "Mod")
    if not re.search(r"\|\s*STR\s*\|\s*DEX\s*\|\s*CON\s*\|\s*INT\s*\|\s*WIS\s*\|\s*CHA\s*\|", text):
        problems.append("is missing the ability table")
    elif not (scores and mods and table_row(text, "Save")):
        problems.append("needs Score, Mod, and Save rows of six numbers in the ability table")
    elif mods != [(score - 10) // 2 for score in scores]:
        problems.append("has an ability modifier that doesn't match its score")
    return creature, problems


def find_blocks(text):
    """Find every stat block in a Markdown document, by its CR line."""
    lines = text.splitlines()
    blocks = []
    for index, line in enumerate(lines):
        if not CHALLENGE.match(line):
            continue
        start = next((i for i in range(index, -1, -1) if HEADING.match(lines[i])), None)
        if start is None:
            blocks.append((None, None, ["needs a heading with the creature's name"]))
            continue
        level, name = len(HEADING.match(lines[start]).group(1)), HEADING.match(lines[start]).group(2)
        end = next((i for i in range(index + 1, len(lines))
                    if HEADING.match(lines[i]) and len(HEADING.match(lines[i]).group(1)) <= level),
                   len(lines))
        creature, problems = read_block(name, "\n".join(lines[start:end]))
        blocks.append((name, creature, problems))
    return blocks
