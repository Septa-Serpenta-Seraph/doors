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

1. **A CC0 pack**, converted with `tools/pack_import.py` (planned) — see
   [Benchmoth's free 8-direction pack](https://benchmoth.itch.io/free-pixel-art-characters-cc0),
   which already ships frame JSON and a ground point, so the importer is mostly arithmetic.
2. **A 3D bake.** The industry answer to "can code make sprites": rig a model, then render
   it in 8 directions with a limited palette and nearest-neighbour sampling. That is how the
   CC0 packs above were made (Benchmoth Sprite Maker, from CC0 models by Quaternius, KayKit
   and Kenney). It is the same pipeline as `spritegen.py` with a real model instead of
   hand-placed rectangles, and it is the one that produces good-looking results.
3. **A person with Aseprite.** The contract is small on purpose so this is a two-hour job,
   not a project. Then `tools/pack_import.py` (or by hand) lays it out to the grid above.

## Rules for anything that lands here

- CC0 or CC-BY with attribution recorded in this file, or our own work. No "free for
  personal use" — this repo is MIT and public.
- No image-generating AI for the art. Renders of hand-made 3D models are fine, and are
  what the CC0 packs above are.
- Keep the direction order and the anchor. A sheet that is beautiful but faces the wrong
  way is a bug, not art.
