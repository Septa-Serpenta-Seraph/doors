#!/usr/bin/env python3
"""
spritegen — the characters, drawn by code.

A sprite sheet should not be a binary blob that only one person can edit. This file
IS the art: the characters are written out below as templates - text, one row per
pixel row - and the palette is applied by code. Change a letter, re-run it, and all
eight directions of every frame of every variant change with it.

Pixel art rules this generator follows, because they are what make generated art look
deliberate instead of machine-made:

  1. A limited palette. Every colour is derived from three: skin, hair, garment.
     Each gets exactly three tones (shadow, base, light) and nothing in between.
  2. A one-pixel outline around the whole silhouette, and only the silhouette - the
     gaps between limbs stay open. See Canvas.outline for why that distinction cost
     us an evening.
  3. Light from the upper left, always. Highlights on the same side of every part.
  4. No anti-aliasing, no gradients, no sub-pixel anything. Every element an even
     width, so nothing lands on a half-pixel.

    python3 tools/spritegen.py              # writes client/sprites/
    python3 tools/spritegen.py --sheet      # also writes a contact sheet to look at
"""
from __future__ import annotations

import argparse
import json
import pathlib

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "client" / "sprites"

W, H = 24, 32                 # one frame
FEET = 30                     # where the boots end, in frame pixels
WALK = 4                      # walk frames
IDLE = 2                      # idle frames
FRAMES = WALK + IDLE
DIRS = 8                      # 0 = screen right, 2 = toward camera, 4 = left, 6 = away

OUTLINE = (23, 19, 31)
TROUSER = (68, 60, 84)        # the two tones have to be far enough apart to tell the
TROUSER_D = (42, 36, 52)      # legs apart in profile, where no gap separates them
SHOE = (46, 35, 31)           # warm dark, so a boot reads as a boot against a cold leg

# the 1px body bob in the walk cycle (the feet themselves are in boots_front/boots_side)
BOB = [0, -1, 0, 0]
IDLE_BOB = [0, -1]

# palette = skin, hair, shirt. Variants are rows in the sheet.
PALETTES = [
    {"name": "adora",  "skin": (201, 143, 107), "hair": (29, 26, 34),   "shirt": (122, 199, 160), "style": "short"},
    {"name": "plum",   "skin": (224, 176, 144), "hair": (90, 58, 32),   "shirt": (143, 122, 224), "style": "long"},
    {"name": "brass",  "skin": (141, 90, 59),   "hair": (201, 162, 39), "shirt": (224, 180, 90),  "style": "short"},
    {"name": "river",  "skin": (240, 206, 180), "hair": (169, 63, 63),  "shirt": (95, 150, 200),  "style": "long"},
]


def tone(c, f):
    """one of three tones from one colour: shadow, base, light. Never anything else."""
    return tuple(max(0, min(255, int(v * f))) for v in c)


class Canvas:
    """a tiny pixel buffer with the four operations pixel art actually needs"""

    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 4)

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.buf[i:i + 4] = bytes((c[0], c[1], c[2], 255))

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.px(xx, yy, c)

    def disc(self, cx, cy, r, c):
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def opaque(self, x, y):
        i = (y * self.w + x) * 4
        return self.buf[i + 3] > 0

    def outline(self, col=OUTLINE):
        """Draw the silhouette outline, and only the silhouette.

        The naive version outlines every transparent pixel that touches an opaque
        one - which fills any 1px interior gap (between the legs, under an arm) and
        welds the parts into one blob. So: flood fill the background from the border
        first, and outline only what that reachable outside actually touches. Interior
        holes stay holes.
        """
        outside = [[False] * self.w for _ in range(self.h)]
        stack = []
        for x in range(self.w):
            for y in (0, self.h - 1):
                if not self.opaque(x, y):
                    stack.append((x, y))
        for y in range(self.h):
            for x in (0, self.w - 1):
                if not self.opaque(x, y):
                    stack.append((x, y))
        while stack:
            x, y = stack.pop()
            if outside[y][x] or self.opaque(x, y):
                continue
            outside[y][x] = True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.w and 0 <= ny < self.h and not outside[ny][nx]:
                    stack.append((nx, ny))

        add = []
        for y in range(self.h):
            for x in range(self.w):
                if not outside[y][x]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.opaque(nx, ny):
                        add.append((x, y))
                        break
        for x, y in add:
            self.px(x, y, col)

    def mirrored(self):
        m = Canvas(self.w, self.h)
        for y in range(self.h):
            for x in range(self.w):
                i = (y * self.w + x) * 4
                if self.buf[i + 3]:
                    j = (y * self.w + (self.w - 1 - x)) * 4
                    m.buf[j:j + 4] = self.buf[i:i + 4]
        return m

    def to_image(self):
        return Image.frombytes("RGBA", (self.w, self.h), bytes(self.buf))


# ---------------------------------------------------------------------------
# THE TEMPLATES
#
# This is the art. Not a composition of rectangles - a drawing, written out one
# row per pixel row, with letters standing for materials. The palette is applied
# by code, so these same templates render as every character in PALETTES.
#
# Why this instead of draw calls: a figure built from overlapping primitives has
# no join between its parts, so the join is nobody's job, and at 24x32 that shows
# up as a duck. Here the shape is authored. A wrong arm is a wrong line of text.
#
#   .  nothing      h hair      H hair lit    g hair shadow
#   s  skin         S skin sh   k skin lit
#   e  eye          m mouth     n nose (skin)
#   t  shirt        T shirt lit d shirt shadow  b belt
#   p  trouser      P trouser shadow            o boot
#
# Rows 0-5 are headroom, the head is rows 6-15, feet land on row 30 (see FEET).
# Elements are even widths on purpose: on a 24-wide grid an 11-wide shape cannot
# be centred, and half-pixel drift is what this technique exists to remove.
# ---------------------------------------------------------------------------

FRONT = [
    "........................",  # 0
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",  # 5
    ".........hhhhhh.........",  # 6  crown
    "........hhhhhhhh........",  # 7
    ".......hHhhhhhhhh.......",  # 8  hair catches the light from the upper left
    ".......hhsssssshh.......",  # 9
    ".......hssssssssh.......",  # 10
    ".......hsessssesh.......",  # 11 eyes
    ".......hssssssssh.......",  # 12
    ".......hssssssssh.......",  # 13
    ".......hsssmmsssh.......",  # 14 mouth
    "........ssssssss........",  # 15 jaw
    "...........ss...........",  # 16 neck
    ".......Tttttttddd.......",  # 17 shoulders, lit arm left, shaded arm right
    ".......Tttttttddd.......",  # 18
    ".......Tttttttddd.......",  # 19
    ".......Tttttttddd.......",  # 20
    ".......Tttttttddd.......",  # 21
    ".......kbbbbbbbbS.......",  # 22 hands at the wrists, belt across
    "........pp....PP........",  # 23 legs: a 4px gap, because the outline claims the
    "........pp....PP........",  # 24 first and last pixel of any gap it can reach
    "........pp....PP........",  # 25 through the outside. 2px clear is a visible gap;
    "........pp....PP........",  # 26 2px outlined was a solid smear that welded the
    "........pp....PP........",  # 27 legs into one block. The gap must out-run the outline.
    "........pp....PP........",  # 28
    "........................",  # 29 boots are drawn by code, so they can walk
    "........................",  # 30
    "........................",  # 31
]

SIDE = [
    "........................",  # 0
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",  # 5
    "........hhhhhh..........",  # 6
    ".......hhhhhhhhhh.......",  # 7
    ".......Hhhhhhhhhh.......",  # 8
    ".......hhhhhsssss.......",  # 9  hair at the back, face at the front
    ".......hhhhssssss.......",  # 10
    ".......hhhhsessss.......",  # 11 eye
    ".......hhhhssssssn......",  # 12 one pixel of nose, outside the head
    ".......hhhhssssss.......",  # 13
    ".......hhhhssmsss.......",  # 14 mouth in profile
    "........hhssssss........",  # 15 jaw
    "...........ss...........",  # 16
    "........tttTTttd........",  # 17 the near arm is a lit strip on the torso
    "........tttTTttd........",  # 18
    "........tttTTttd........",  # 19
    "........tttTTttd........",  # 20
    "........tttTTttd........",  # 21
    "........bbbbbbbb........",  # 22
    ".........PPPppp.........",  # 23 two legs, told apart by tone, not by a gap
    ".........PPPppp.........",  # 24
    ".........PPPppp.........",  # 25
    ".........PPPppp.........",  # 26
    ".........PPPppp.........",  # 27
    ".........PPPppp.........",  # 28
    "........................",  # 29
    "........................",  # 30
    "........................",  # 31
]

HEAD_ROWS = set(range(6, 16))


def materials(pal):
    """letter -> colour. Three tones per material and nothing in between."""
    skin, hair, shirt = pal["skin"], pal["hair"], pal["shirt"]
    return {
        "h": hair, "H": tone(hair, 1.30), "g": tone(hair, 0.70),
        "s": skin, "S": tone(skin, 0.82), "k": tone(skin, 1.12),
        "e": (26, 22, 30), "m": (150, 96, 92), "n": skin,
        "t": shirt, "T": tone(shirt, 1.30), "d": tone(shirt, 0.72),
        "b": tone(shirt, 0.55),
        "p": TROUSER, "P": TROUSER_D, "o": SHOE,
    }


def check_templates():
    """A template row of the wrong width is a silent smear. Make it loud instead."""
    for name, tpl in (("FRONT", FRONT), ("SIDE", SIDE)):
        if len(tpl) != H:
            raise SystemExit(f"spritegen: {name} has {len(tpl)} rows, expected {H}")
        for i, row in enumerate(tpl):
            if len(row) != W:
                raise SystemExit(f"spritegen: {name} row {i} is {len(row)} wide, expected {W}: {row!r}")
            bad = sorted(set(row) - set("." + "".join(materials(PALETTES[0]).keys())))
            if bad:
                raise SystemExit(f"spritegen: {name} row {i} has unknown material(s) {bad}")


def stamp(c, tpl, pal, dy=0, dx_head=0, mirrored=False, face_to_hair=False):
    """lay a template into a canvas, applying the palette"""
    m = materials(pal)
    for y, row in enumerate(tpl):
        if y in HEAD_ROWS:
            if face_to_hair:                       # the back of a head is hair
                row = "".join("h" if ch in "seSkmn" else ch for ch in row)
            if dx_head:                            # a quarter turn: the head shifts
                row = ("." * dx_head + row[:-dx_head]) if dx_head > 0 else (row[-dx_head:] + "." * -dx_head)
        if mirrored:
            row = row[::-1]
        for x, ch in enumerate(row):
            if ch != ".":
                c.px(x, y + dy, m[ch])


def boots_front(c, pal, frame, dy=0):
    """Feet do the walking; the legs stay put and never merge into one block."""
    m = materials(pal)
    left, right = (7, 29), (14, 29)
    lift = None
    if frame == 1:
        left, lift = (6, 28), "L"
    elif frame == 3:
        right, lift = (15, 28), "R"
    for x, y in (left, right):
        c.rect(x, y + dy, 3, 2, m["o"])
    if lift:                                       # the raised foot, one row up
        x, y = (left if lift == "L" else right)
        c.rect(x, y + dy, 3, 1, m["o"])


def boots_side(c, pal, frame, dy=0):
    m = materials(pal)
    back, front = 8, 12
    if frame == 1:
        back, front = 6, 14                        # the stride, widest in profile
    elif frame == 3:
        back, front = 9, 11                        # the pass, feet together
    c.rect(front, 29 + dy, 4, 2, m["o"])           # front boot drawn over the back one
    c.rect(back, 29 + dy, 4, 2, tone(m["o"], 0.72))  # the far boot is a darker leather


def long_hair(c, pal, d, dy=0):
    """style: long - two columns of hair down past the shoulder"""
    m = materials(pal)
    if d in (5, 6, 7):                             # seen from behind: it covers the back
        c.rect(7, 11 + dy, 10, 8, m["h"])
    else:
        c.rect(6, 10 + dy, 1, 9, m["h"])
        c.rect(17, 10 + dy, 1, 8, m["h"])


def build_frame(pal, d, frame):
    """one sprite: which way it faces, and where in the walk cycle it is"""
    c = Canvas()
    walking = frame < WALK
    dy = (BOB[frame % WALK] if walking else IDLE_BOB[(frame - WALK) % IDLE])

    if d in (1, 2, 3):                             # toward the camera, and its turns
        stamp(c, FRONT, pal, dy=dy, dx_head={1: 1, 2: 0, 3: -1}[d])
        boots_front(c, pal, frame, dy)
    elif d in (5, 6, 7):                           # and away from it
        stamp(c, FRONT, pal, dy=dy, dx_head={5: -1, 6: 0, 7: 1}[d], face_to_hair=True)
        boots_front(c, pal, frame, dy)
    else:                                          # 0 faces right; 4 is its mirror
        stamp(c, SIDE, pal, dy=dy)
        boots_side(c, pal, frame, dy)
        if d == 4:
            c = c.mirrored()
    if pal["style"] == "long":
        long_hair(c, pal, d, dy)

    c.outline()
    return c


def main():
    ap = argparse.ArgumentParser(description="draw the doors characters as pixel art")
    ap.add_argument("--sheet", action="store_true", help="also write a contact sheet")
    args = ap.parse_args()

    check_templates()
    OUT.mkdir(parents=True, exist_ok=True)
    sheet_w = DIRS * FRAMES * W
    sheet_h = len(PALETTES) * H
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    for row, pal in enumerate(PALETTES):
        for d in range(DIRS):
            for f in range(FRAMES):
                img = build_frame(pal, d, f).to_image()
                sheet.paste(img, ((d * FRAMES + f) * W, row * H), img)

    name = "reference-characters.png"      # deliberately NOT the live sheet
    sheet.save(OUT / name)
    manifest = {
        "image": name,
        "tile": [W, H],
        "scale": 2,
        "walk_frames": WALK,
        "idle_frames": IDLE,
        "anchor": [12, FEET],
        "columns": "dir * 6 + frame (frames 0-3 walk, 4-5 idle)",
        "directions": "0 right, 2 toward camera, 4 left, 6 away",
        "variants": [{"row": i, "name": p["name"], "skin": "#%02x%02x%02x" % p["skin"],
                      "hair": "#%02x%02x%02x" % p["hair"], "shirt": "#%02x%02x%02x" % p["shirt"],
                      "style": p["style"]} for i, p in enumerate(PALETTES)],
    }
    (OUT / "reference-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT / name}  ({sheet_w}x{sheet_h}, {len(PALETTES)} palettes x "
          f"{DIRS} directions x {FRAMES} frames)")
    print("  NOTE: this is reference art, not the shipped sprites. The game loads")
    print("        client/sprites/characters.png + manifest.json; anything matching that")
    print("        contract takes over. See client/sprites/README.md.")

    if args.sheet:
        # a magnified contact sheet, so a human can actually see what was generated
        z = 4
        big = sheet.resize((sheet_w * z, sheet_h * z), Image.NEAREST)
        bg = Image.new("RGBA", (big.width + 16, big.height + 16), (24, 20, 32, 255))
        bg.paste(big, (8, 8), big)
        d = ImageDraw.Draw(bg)
        for row in range(len(PALETTES)):
            d.text((8, row * H * z + 4), PALETTES[row]["name"], fill=(240, 217, 138))
        for dd in range(DIRS):
            d.text((8 + dd * FRAMES * W * z, big.height + 8), str(dd), fill=(122, 199, 160))
        path = OUT / "contact-sheet.png"
        bg.save(path)
        print(f"wrote {path}  ({bg.width}x{bg.height}) — look at this one")


if __name__ == "__main__":
    main()
