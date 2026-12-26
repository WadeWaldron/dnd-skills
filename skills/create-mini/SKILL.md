---
name: create-mini
description: Turns a D&D character into a 3D-printable miniature, from a written description to concept pictures to a scaled, checked STL file, using an image model and Meshy on fal.ai plus Blender. Use when the user wants a mini, a miniature, a figurine, a model to 3D print, or an STL of a player character, NPC, or monster, or wants to check, rescale, or compare a 3D model of one.
license: CC0-1.0
compatibility: Requires Python 3, Blender 4.2 or later, and the fal.ai connector for the paid steps
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*)
---

# Create Mini

A mini starts as four matching pictures of the character: front, back, and both sides. Meshy turns them into a 3D model, and a script scales and checks it for printing. The pictures and the model cost money, so each one is settled before it is made.

## Before Starting

Check these before asking the user anything about the mini. If one is missing, stop, and tell the user what to install or connect.

- **Blender 4.2 or later:** `blender --version || /Applications/Blender.app/Contents/MacOS/Blender --version`. On Windows, look in `C:\Program Files\Blender Foundation`.
- **The fal.ai connector:** its tools, such as `estimate_cost` and `run_model`, are available. Some agents have to search for them first. Skip this check when the user only wants to measure, rescale, or compare a model they already have, because that only needs Blender.

## Workflow

1. **Gather the inputs.**
   - Who the character is. Read their campaign file (Players, NPCs, or Monsters) for their look, gear, and personality.
   - What the user has now, and what they want to change. An existing mini, a sketch, or a favorite feature is worth keeping.
   - The height. See **Height**.
   - The user's printer, if known: resin or filament, and the nozzle size. A 0.4 mm nozzle needs thicker parts than resin does.
   - Where the files go: a folder named for the character, beside their campaign file. For example, `Players/Fridwell/` for `Players/Character_Fridwell_Nickelplenty.md`.
2. **Write a description** of the mini for the user to read: build, proportions, pose, head, clothing or armor, hands, and gear, in short lines. It costs nothing to change, so settle the look here. Point out anything that won't print well, using **Printing Needs** in [references/picture-prompts.md](references/picture-prompts.md).
3. **Draw the front.** Look up the price, then make one picture with the Front prompt in [references/picture-prompts.md](references/picture-prompts.md). Check it against **Proportions** in the same file, since a stocky picture makes a stocky mini. Show it to the user and wait for their okay. Use an edit for small changes, instead of drawing it again.
4. **Draw the back and both sides** from the approved front picture, using the Back and Sides prompts.
5. **Compare the four pictures** side by side. Each item has to be in the same place in every picture: the weapon, the hands, the side gear, the hat, and the hem. Check that left and right are correct in the back view. Fix any mismatch with an edit before going on, because the model can't, and will smear or double the part.
6. **Generate the model.** Look up the price and get a clear yes. Then run Meshy as described in **Generating the Model**.
7. **Find the top of the head.** Download the model and run:
   `python3 ${CLAUDE_SKILL_DIR}/scripts/measure_mini.py "{{model_file}}" "{{folder}}/{{Name}}_Ruler.png"`
   The picture shows the model in front of a ruler marked in percent. If the left half doesn't show the character's face, run it again with `--turn 90`, `--turn 180`, or `--turn -90`, and `--force`. Then read the percentage at the top of the head, as described in **Height**.
8. **Prepare and check the model.** Use the same `--turn`, if there was one:
   `python3 ${CLAUDE_SKILL_DIR}/scripts/prepare_mini.py "{{model_file}}" "{{folder}}/{{Name}}_{{height}}mm.stl" --height {{height}} --head-top {{percent}}`
   See **Checking the Model** for what to look for in the views picture it saves.
9. **Save the files** in the character's folder: the STL, the views picture, and the four pictures, named `{{Name}}_Front.png`, `{{Name}}_Back.png`, `{{Name}}_Left.png`, and `{{Name}}_Right.png`. The pictures are the painting guide.
10. **Report** where the files are, the character's height, the size of the whole mini, anything the check found, and the total cost.

## Rules

### Paid Steps

- Before each paid step, look up the exact price with the `estimate_cost` tool. Give it in Canadian dollars unless the user prefers another currency, converting from US dollars at the current rate.
- Get a clear yes for each paid step. Approval of a picture is not approval to generate the model.
- List any concerns before generating, not after. A concern raised after the money is spent is a wasted run.
- Show the result and stop after each paid step.
- Keep a running total, and report it at the end.
- Leave the user's name, players' names, and campaign details out of prompts. Describe the character instead.

### Height

Scale the mini to the character's real height, at about 5.6 mm per foot. An average adult human or elf is 32 mm. Use that when the character's height isn't known. The height runs from the floor to the top of the head. Hats, crowns, and raised weapons go above it, so the whole mini can be taller.

| Size                          | Height      |
| ----------------------------- | ----------- |
| Average human or elf (5'9")   | 32 mm       |
| Tall human (6 feet)           | 33.5 mm     |
| Dwarf (4 feet 6)              | 25 mm       |
| Halfling or gnome (3 to 4 ft) | 17 to 22 mm |

Read the top of the head from the ruler picture, to the nearest percent. Count normal hair, but not a hat, a crown, or tall hair. When something covers the top of the head, estimate it: the eyes sit about halfway between the chin and the top of the head.

If the mini has to stand next to minis the user already has, ask for the height of one, from the soles of the feet to the top of the head without the base, and the height of the character it shows. Use that scale instead. HeroForge minis run slightly larger, at about 33.5 mm for an average adult.

Small characters can go a few millimeters taller so their details print. Ask the user when unsure.

### Generating the Model

Use the newest Meshy multi-image model on fal.ai. Find it with `search_models`, and check its settings with `get_model_schema`. For Meshy 7.5 (`meshy/v7.5/multi-image-to-3d`):

- `image_urls`: the four pictures, front first.
- `geometry_resolution`: `"4k"`, for the most detail.
- `should_texture`: `false`. The mini is printed in one color, and the pictures are the painting guide.
- `image_enhancement`: `false`, so the model follows the pictures exactly.
- `symmetry_mode`: `"off"`. Characters are rarely symmetrical.
- `should_remesh`: `false`, which keeps the full detail.
- `target_formats`: `["stl"]`.

Meshy takes a few minutes. Wait for the result with `wait_for_jobs`, and never submit it again to check on it, because each submission is charged.

### Checking the Model

`prepare_mini.py` prints PASS when the model is one solid piece with no holes, and lists any problems otherwise. It also reports:

- **Size:** width, depth, and height of the whole mini in millimeters, including any hat or raised weapon.
- **Floor contact:** how wide an area touches the floor. A small area means the mini may tip over or need a base to stand.
- **Thin spots:** how much of the surface is thinner than `--min-thickness`, and where. The default, 0.4 mm, suits a 0.2 mm nozzle. Use 0.8 for a 0.4 mm nozzle and 0.2 for resin.

Look at every view in the views picture, comparing it to the four pictures. Common flaws:

- A doubled or smeared part, where the pictures disagree.
- A seam down the middle of an arm or a piece of armor, where the front and back meet.
- A part that is too deep or shallow, such as a pouch stretched toward the back.
- A gap under a coat hem, or something floating off the body.

Small flaws can be fixed in Blender for free, such as moving, shrinking, or thickening a part. Save the fixed model as a new file, and keep the original. Run `prepare_mini.py` on the fixed file to check it again.

### Comparing Versions

To compare two models of the same mini, such as two generators or a fixed and an original version, run:

`python3 ${CLAUDE_SKILL_DIR}/scripts/compare_minis.py "{{first.stl}}" "{{second.stl}}" "{{folder}}/{{Name}}_Compare.png"`

Both models need to be facing forward and scaled to the right character height. Run `prepare_mini.py` on each first.

### Props and Weapons

This skill is for figures. A sword, shield, or other exact shape comes out better built directly in Blender than generated from a picture.

## Limits

- Never start a paid step without a clear yes for that step.
- Never replace a file the user already has. Save new versions under a new name.
- Do not add a base. Users add their own.
