# Changelog

All notable changes to the `dnd-skills` plugin. Versions follow [Semantic Versioning](https://semver.org).

## [2.0.0] - 2026-12-26

### Changed
- `lookup-creatures` uses the 330 monsters from the 2024 rules (SRD 5.2.1) in place of the 2014 ones. Stats are different, and full stat blocks use the 2024 layout, with initiative, a save for every ability, gear, and proficiency bonus.
- Some monsters have new names. Goblin is now Goblin Warrior, Goblin Minion, and Goblin Boss, and Thug is now Tough. Looking up part of a name suggests the monsters that contain it. Drow, Duergar, Deep Gnome, Lizardfolk, and Orc aren't in the 2024 SRD.
- `create-encounter` writes and checks stat blocks in the 2024 layout only. Encounters with 2014 stat blocks no longer pass the validator. They still work at the table, or you can replace their stat blocks with the 2024 versions.
- Similar environments are combined, such as Hill and Hills. Searching for either still works.

### Added
- Your own monsters: `lookup-creatures` and `create-encounter` also find stat blocks saved in your campaign's `Monsters` folder. A monster with the same name as an SRD monster replaces it. A new script checks that your stat blocks can be found.

## [1.2.0] - 2026-12-19

### Added
- `create-mini` skill: turns a character into a 3D-printable miniature. It writes a description, draws matching front, back, and side pictures, and generates a model with Meshy on fal.ai, showing the price and getting your okay before each paid step. A script scales the model by the character's height, so a raised weapon or tall hat doesn't shrink the figure. It also checks that it is one solid piece, finds thin spots, and saves a picture of it from six sides. Another script compares two versions side by side. Needs Blender and the fal.ai connector, and checks for both before it starts.

## [1.1.0] - 2026-09-28

### Added
- `damage-severity` has a new damage table: four severities (Minor, Setback, Dangerous, and Deadly) in two-level steps, each with an average and several dice options, and never more than 20 dice. It comes with matching save DCs and attack bonuses, and examples for each severity.

### Changed
- `create-trap` and `create-puzzle` use the four new severities and their numbers. Trap and puzzle documents that use the Nuisance severity no longer pass their validators; they still work at the table.
- Game content copied from published books now comes only from the D&D System Reference Documents (SRD 5.1 and 5.2), with the required attribution. See `NOTICE.md`.
- `create-treasure` describes typical coins, gems, art, and magic items per Challenge tier in short summaries instead of roll tables.
- 2024 rules wording: surprise means Disadvantage on Initiative in `create-puzzle` and `create-trap`, narrative hazards use Hit Point Dice, and the character sheet shows Heroic Inspiration, Passive Perception, and Hit Point Dice. Narrative hazards written with "Hit Die" no longer pass their validator.
- `create-shop` uses the 2024 (SRD 5.2) equipment, prices, and services. New items include equipment packs, arcane focuses, holy symbols, firearms, saddles, ships, lodging and meals by quality, hirelings, and spellcasting services. Items that are no longer part of the rules, such as the abacus and hourglass, are gone. Magic items are priced by rarity.

## [1.0.0] - 2026-09-26

### Added
- `create-npc` skill: builds NPCs with appearance, voice, goals, secrets, connections, social check DCs set by attitude, and what they can offer the party. Includes random prompt tables and a validator.

### Changed
- The plugin now follows full semantic versioning: major for breaking changes, minor for new features, patch for fixes.

## [0.4.0] - 2026-09-13

### Removed
- `calculate-xp-threshold` and `validate-encounter` skills. Their math is now part of `create-encounter`.

### Changed
- `create-encounter` uses the 2024 Dungeon Master's Guide XP budgets. Difficulties are now Low, Moderate, and High, with no monster-count multiplier. Mixed-level parties are supported.
- `create-trap` and `create-puzzle` follow fill-in templates with fixed rules for DCs, damage, and consequences.
- Scripts run without an approval prompt in Claude Code while their skill is active.
- Every skill description says when to use the skill.

### Added
- `create-encounter` can check the difficulty of an existing encounter.
- Validation scripts for encounters, traps, and puzzles. Each checks a finished document, including one placed inside a larger file.

## [0.3.0] - 2026-09-13

### Changed
- `create-narrative-hazard` rebuilt around a fixed template with clear rules for clocks, position, edges, complications, and endings. Damage scales with party level and is sized to drain resources rather than kill.

### Added
- Opportunities in narrative hazards: optional prizes the party can go after instead of the goal.
- Validation script for narrative hazards.

## [0.2.1] - 2026-09-13

### Changed
- `lookup-creatures` installs about 13 MB smaller.
- New campaigns get updated Dungeon Master instructions from `initialize-campaign`.

## [0.2.0] - 2026-09-13

### Added
- `create-character-sheet` skill: a printable character sheet and spell cards built from one data file.

### Changed
- `initialize-campaign` creates folders and instruction files with a script.

## [0.1.0] - 2026-09-13

### Added
- First release as a Claude Code plugin and marketplace.
