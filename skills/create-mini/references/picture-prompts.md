# Picture Prompts

Prompts for the four pictures a mini is built from. Fill in the bracketed parts. Each prompt is written for an image model that takes plain sentences, such as Nano Banana. The side and back prompts edit the approved front picture, so pass that picture in as the input image.

## Contents

- [Printing Needs](#printing-needs)
- [Proportions](#proportions)
- [Front](#front)
- [Back](#back)
- [Sides](#sides)
- [Fixing One Picture](#fixing-one-picture)

## Printing Needs

The 3D model copies the picture, flaws included. A gap in the picture becomes a gap in the plastic. Put these in the front prompt, so the later pictures inherit them:

- Thick, solid forms. Nothing thinner than a finger at mini size.
- Coats, cloaks, robes, and tails hang to the floor and rest on it all the way around, so they hold the figure up.
- Weapons and tools are short and thick, and touch the body: a sword against a leg, a staff gripped close, a wrench resting on a shoulder.
- Nothing loops away from the body with open space inside, such as a cable arching off an arm or a strap hanging free.
- Coils and chains wrap tight against what they sit on.
- Fewer, bigger details: large rivets, chunky locks of hair, wide trim. No scratches, small screws, or buttonholes.
- Pouches, books, and side gear face straight forward, so their depth isn't a guess.
- No smoke, flames, magic effects, particles, or wisps. Those get painted.
- No base. The model ends at the soles of the feet.

## Proportions

Say the proportions outright in the front prompt, because image models tend to draw miniatures short and stocky. Count in heads: how many times the head, from chin to crown, fits into the full height.

| Character         | Proportions                                                                         |
| ----------------- | ----------------------------------------------------------------------------------- |
| Human, elf, orc   | About six heads tall, long legs, slim waist, head and hands only slightly oversized |
| Halfling or gnome | About five heads tall, small and slim or rounded to suit the character              |
| Dwarf             | About four and a half heads tall, broad shoulders, thick limbs, short legs          |

Adjust for the character's own build, and make someone stocky only when their description says so. Chunky details print better, especially on a filament printer, so make the clothing folds, hair, hands, boots, and gear thick, and keep the body's height and build natural. When checking the front picture, count the heads and make sure the legs, from crotch to sole, are about 45% of the height of a human, elf, or orc. Long coats and baggy trousers add width, so draw them close to the body.

## Front

Settings: 3:4, 2K, PNG.

```
Full-body character design for a tabletop fantasy miniature, meant to be turned into a 3D-printable sculpt. [Who they are: species, build, and role, in one sentence.] [Proportions, from the table above, such as "Natural adult proportions, about six heads tall, long legs, slim waist, head and hands only slightly oversized."] [Pose. Keep it calm and grounded: standing upright with feet shoulder-width apart and level on the ground, facing the viewer, turned very slightly.]

Head: [hat, hair, face, beard, in order from the top.]

Body: [armor or clothing. Say what hangs to the floor.]

Hands: [what each hand does. Say where any weapon or tool touches the body.] Exactly two arms and two hands.

Belt: [side gear, each item facing straight forward.]

Style: painted tabletop miniature look, natural body proportions for this character, with chunky, simplified details, clothing, hair, and gear, deep clean folds, solid thick forms, no thin dangling straps, no wisps, no smoke or particle effects. Arms and gear held close to the body. Smooth, solid, matte sculpture with real three-dimensional forms, no ink outlines. Even, soft studio lighting with minimal shadows, plain flat light grey background, entire figure visible from head to feet with a margin all around, eye-level camera. One single figure only, no base, no text, no labels.
```

## Back

Pass in the approved front picture.

```
Draw this exact same character from directly behind, as the matching back view for a character turnaround sheet used to build a 3D model. The character has not moved: identical pose, proportions, scale, colors, materials and art style. Only the camera has moved, to exactly the opposite side, at the same eye level and distance. [Front-only features, such as the face or a chest emblem] are not visible.

Left and right are swapped in a view from behind:
- [The item on the right side of the front picture] is now on the LEFT side of the picture. [Where it is and what it touches.]
- [The item on the left side of the front picture] is now on the RIGHT side of the picture.
- [Side gear: which hip each item is on, and which side of the picture it shows on.]

What is seen from behind:
- [Back of the head and hat.]
- [Back of the clothing. Say that the hem rests on the ground all the way around and spreads to the same width as in the front view.]
- [Arms, gear, and anything worn on the back.]

Nothing extra on the back: [list anything the model might invent, such as a backpack, weapon, or cape]. Thick solid forms, no thin dangling parts. Same plain flat light grey background and even lighting, full figure from head to floor at the same size and position in the frame. One single figure, two arms, two hands, no text, no labels.
```

## Sides

Make one picture for each side. Pass in the approved front picture, and the back picture once it is approved.

```
Draw this exact same character from the side, as the matching [left / right] side view for a character turnaround sheet used to build a 3D model. The character has not moved: identical pose, proportions, scale, colors, materials and art style. Only the camera has moved, a quarter turn around the figure, at the same eye level and distance. The character faces toward the [left / right] edge of the picture, and we see their [left / right] side.

What is seen from this side:
- [Profile of the head, hat, nose, and beard.]
- [The arm on this side, and what it holds or touches.]
- [Side gear on this hip, facing forward, with its full depth visible.]
- [How far the clothing sticks out in front and behind, and that the hem rests on the floor.]
- [Anything on the far side that pokes into view, such as a weapon on the other shoulder.]

Same plain flat light grey background and even lighting, full figure from head to floor at the same size and position in the frame. One single figure, two arms, two hands, no text, no labels.
```

The character's left side is on the right of the front picture. Say both, since image models mix them up.

## Fixing One Picture

Use an edit for a small mismatch, instead of drawing the picture again. Name only what changes, and list everything that must stay.

```
Edit this picture. Make only the change below, and keep everything else exactly as it is: same character, face, [hat, armor, gear], pose, proportions, colors, art style, framing and background.

[The change. Describe what is wrong now, then what it should look like.]
```

To make one picture match another, pass in both pictures and say which is which: "The first image is the back view. The second image is the front view. Edit the first image so its [part] matches the second image."
