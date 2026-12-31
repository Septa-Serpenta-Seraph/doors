# ART.md — how art gets made here

Read `client/sprites/README.md` for the sprite *contract* (grid, directions, anchor).
This file is the policy and the technique.

## The policy

Adora's rules, and they are the reason this file exists:

1. **No AI-generated art.** A render of a hand-made 3D model is fine — that is a camera, not
   a generator. Nothing drawn by an image model. Ever.
2. **Prefer code.** If art can be a program, it should be: it can be re-run, reviewed in a
   diff, and regenerated for every direction and frame when one number changes.
3. **Free and open source, or ours.** CC0 or CC-BY with attribution recorded next to the
   asset. Nothing of unclear provenance.
4. **Direction order and anchor are law.** A beautiful sheet facing the wrong way is a bug.

## The technique ladder

We are at rung 1, aiming at rung 2. Rung 3 is a person, and it is welcome any time.

### 1. Composing from rectangles — where we are now

`tools/spritegen.py` builds a figure out of `rect` and `disc` calls. It is fast to write and
it produced a working, palette-swapped, 8-direction sheet. **It also produced a duck.** Head
and body as separate primitives means their join is nobody's job, and at 24×32 there is no
room for a join to be nobody's job.

Keep it. It is a working reference implementation of the contract, and the outline, palette
and atlas code around it is all correct — only the figure construction is weak.

### 2. Templates — the next rung

Write the sprite out as **text in the source**, one row per pixel row, with letters standing
for materials. The palette is applied by code, so the same template yields every colour.

```python
# 24 wide, feet on row 30. '.' = transparent. Keep every element an even width:
# on a 24-wide grid an 11-wide shape cannot be centred, and one-pixel drift is
# exactly the sloppiness this technique exists to remove.
FRONT = [
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    ".........hhhhhh.........",
    ".......hhhhhhhhhh.......",
    ".......hssssssssh.......",
    ".......hssssssssh.......",
    ".......hsesssessh.......",
    ".......hssssssssh.......",
    ".......hssssssssh.......",
    "........hssssssh........",
    ".........ssssss.........",
    "..........ssss..........",
    "........tttttttt........",
    ...
]
LEGEND = {"h": "hair", "H": "hair_light", "s": "skin", "S": "skin_shadow",
          "e": "eye", "t": "shirt", "T": "shirt_light", "d": "shirt_shadow",
          "p": "trouser", "P": "trouser_dark", "b": "boot"}
```

Why this is better than rung 1: **you can see the art in the editor, and it diffs.** A wrong
arm is a wrong line of text, not an emergent property of three overlapping rectangles. It is
still pure code, still palette-swapped, still regenerated for 8 directions and 6 frames — but
the shape is authored instead of approximated.

Author one view (front), then derive: back = front with the face legend swapped for hair,
left = right mirrored, quarter turns = front with the head shifted one pixel. Author the four
cardinal views properly; derive the rest.

### 3. A person with Aseprite

The contract is small on purpose. Give someone the legend above, the grid from
`client/sprites/README.md`, and a free afternoon, and it drops in with no code change. Zar and
Lu already do this kind of work — the desk-pet pack is proof.

## Rules learned the hard way, both from rung 1

- **The outline is the silhouette, not the gaps.** Outlining every transparent pixel that
  touches an opaque one fills any 1px interior gap — two legs become one dark mass. Flood fill
  the background from the border first, then outline only what that outside actually touches.
- **Legs cannot walk through each other at this size.** Two 3px legs swinging ±2px always
  re-merge. Keep the legs fixed and move the feet; the read is the same and the silhouette
  survives.
- **Three tones per material, no more.** base, shadow, light. A fourth tone at 24×32 is
  mud. Light from the upper left, always.
- **One-pixel anchor discipline.** The anchor is the foot point; if the boots do not end
  exactly on that row the character floats.

## Regenerating

```bash
python3 tools/spritegen.py --sheet      # writes client/sprites/reference-*
```

The output is `reference-*` on purpose: it is the generator's proof of life, not shipped art.
The game loads `client/sprites/characters.png` + `manifest.json`, and falls back to the vector
figures in `client/index.html` when those are absent.
