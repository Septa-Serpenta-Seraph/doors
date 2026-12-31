# sprites

**This folder is a socket, not a pile of art.** Whatever sheet is installed here is what
the game draws; if nothing is installed, the client falls back to the vector figures drawn
in code. No other file needs to change when art arrives.

## The contract

To take over the characters, drop in two files:

```
client/sprites/characters.png     the sheet
client/sprites/manifest.json      how to read it
```

```json
{
  "image": "characters.png",
  "tile": [24, 32],
  "scale": 2,
  "walk_frames": 4,
  "idle_frames": 2,
  "anchor": [12, 30],
  "variants": 4
}
```

- **Grid, not a frame table.** One row per character variant, one column per frame:
  `column = direction * (walk_frames + idle_frames) + frame`. Frames `0..walk-1` are the
  walk cycle, `walk..walk+idle-1` are idle.
- **Directions** are 0–7 in the order the game already speaks:
  `0 = screen right, 2 = toward the camera, 4 = left, 6 = away`, and 1/3/5/7 are the
  quarter turns between them.
- **`anchor`** is the sprite's foot point inside a cell. The game puts that point on the
  floor tile, so the character stands on the ground instead of hovering.
- **`scale`** is how many screen pixels per sheet pixel. `2` gives the chunky look that
  matches the room. Keep it a whole number or the art turns to mush.

## What is here now

| File | What it is |
|---|---|
| `reference-characters.png` | what `tools/spritegen.py` produces. **Not shipped** — it is a working reference implementation of the contract, and honest about being weaker art than the vector figures. |
| `reference-manifest.json` | the manifest for the above. |
| `contact-sheet.png` | the same thing at 4x, to look at with human eyes. |

Copy those two over `characters.png` / `manifest.json` if you ever want to see the sprite
path running; delete them again to go back to vectors.

## Where a real sheet can come from

In priority order, per the rules above:

1. **Code.** `tools/spritegen.py` is the house artist and is expected to get better. The next
   technique for it is in `docs/ART.md`: author each view as a *template* — the sprite written
   out as readable text in the source, with the palette applied by code — instead of composing
   sprites from rectangles. Composing from rectangles is what produced a duck-shaped profile.
2. **A person with Aseprite.** The contract is small on purpose so this is a two-hour job, not
   a project. Lu and Zar already do this well. Hand it the legends in `docs/ART.md` and the
   grid above and it drops in.
3. **A CC0 pack**, as an interim placeholder, converted with `tools/pack_import.py` (planned) —
   for example [Benchmoth's free 8-direction pack](https://benchmoth.itch.io/free-pixel-art-characters-cc0),
   which is CC0, is a render of hand-made 3D models (so rule 1 is satisfied), and already ships
   per-frame JSON with a ground point, so the importer is mostly arithmetic. Its theme is
   fantasy adventuring, which is why it is a placeholder and not the plan.

## Rules for anything that lands here

**These are Adora's rules and they are not negotiable in this repo.**

1. **No AI-generated art.** Not for sprites, not for tiles, not for the wood frame around a
   button. Renders of hand-made 3D models are fine — that is a camera, not a generator — but
   nothing drawn by an image model. If art needs to exist and no human made it, the answer is
   the code path below, not a prompt.
2. **Prefer code.** `tools/spritegen.py` is the house artist: art that is a *program* can be
   re-run, tuned, reviewed in a diff, and regenerated for every direction and frame when one
   number changes. Any hand-drawn sheet is welcome, but "can this be generated instead?" is the
   first question.
3. **Free and open source, or ours.** CC0 or CC-BY with attribution recorded in this file.
   No "free for personal use", no paid commercial licences, no asset of unclear provenance.
   This repo is MIT and public.
4. **Keep the direction order and the anchor.** A sheet that is beautiful but faces the wrong
   way is a bug, not art.
