---
name: lookup-creatures
description: Searches the D&D 5e monster list (2024 rules) and the campaign's own monsters by XP, type, environment, and size, and returns full stat blocks by name. Use when the user wants monster ideas, a stat block, creatures that fit a theme or XP budget, or to add their own monster to the campaign.
license: CC0-1.0 AND CC-BY-4.0
compatibility: Requires Python 3
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*)
---

# Lookup Creatures

This skill finds thematic and level-appropriate monsters. It works in two phases: **Discovery** (finding candidates) and **Detail** (getting full stat blocks).

It searches the 330 creatures in the SRD 5.2.1 and the stat blocks in the campaign's `Monsters/` folder. See **Campaign Monsters**.

## Phase 1: Discovery (Thematic Search)

Use this to find a "menu" of potential monsters based on theme, environment, and XP budget. It prints a summary table.

### Filters

- `--target-xp`: Find creatures near this XP value.
- `--types`: Comma-separated list, such as "Undead, Monstrosity".
- `--subtypes`: Comma-separated list, such as "Goblinoid, Devil".
- `--environments`: Comma-separated list. The options are Abyss, Any, Arctic, Astral Plane, Caverns, Coastal, Desert, Ethereal Plane, Feywild, Forest, Grassland, Hell, Hills, Jungle, Laboratory, Mountains, Plane Of Air, Plane Of Earth, Plane Of Fire, Plane Of Water, Ruin, Settlement, Sewer, Shadowfell, Swamp, Temple, Tomb, Tundra, Underdark, Underwater, Urban, and Water.
- `--sizes`: Comma-separated list, such as "Medium, Large".
- `--max-results`: Default 10.

### Example

`python3 ${CLAUDE_SKILL_DIR}/scripts/lookup_creatures.py --environments "Forest" --types "Beast" --target-xp 450`

## Phase 2: Detail (Get Stat Blocks)

Once the creatures are chosen, use this to get their full stat blocks.

- `--names`: Comma-separated list of exact creature names.
- `--full`: Print full stat blocks instead of the summary table.

### Example

`python3 ${CLAUDE_SKILL_DIR}/scripts/lookup_creatures.py --names "Dire Wolf, Wolf" --full`

A `NOTE` line lists any name that wasn't found, with similar names. For example, Goblin suggests Goblin Boss, Goblin Minion, and Goblin Warrior. Pick the one that fits, or ask the user, and look it up by that name. If nothing similar comes up, search by type and XP instead, or use the **customize-creature** skill to reskin a creature that fits.

## Campaign Monsters

Users can add their own monsters: homebrew, reskins from the **customize-creature** skill, or notes from books they own. The lookup reads every Markdown file in the campaign's `Monsters/` folder.

- The lookup uses the `Monsters/` folder in the working directory. If the campaign is somewhere else, add `--campaign "{{campaign_root}}"`.
- The table's **Source** column says whether a creature comes from the SRD or the campaign.
- A campaign monster replaces an SRD monster with the same name.
- Pass along any `WARNING` lines, which name the files that need fixing.

To add a monster:

1. Get the full stat block of a similar creature with `--full`, and save it in `Monsters/` as its own file.
2. Edit it, keeping the same layout. The heading is the creature's name, and the **Environments** line is what `--environments` searches.
3. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/validate_monster.py "{{file}}"`. Fix every problem it lists and run it again, until it prints `PASS`.

Copy stat blocks from books only when the user provides them. Don't write them from memory.

## Guidelines for the Assistant

1. **Curate the Menu:** When searching for candidates, present the summary table to the user and explain *why* these monsters fit the requested theme.
2. **Mix Roles:** For complex encounters, search for a "Leader" (high XP target) and "Minions" (low XP target) separately to build a dynamic fight.
3. **Wait for Selection:** Do not fetch full stat blocks until the encounter composition is finalized and validated.
