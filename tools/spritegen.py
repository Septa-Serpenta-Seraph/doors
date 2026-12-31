#!/usr/bin/env python3
"""
spritegen — the characters, drawn by code.

A sprite sheet should not be a binary blob that only one person can edit. This file
IS the art: change a number here, re-run it, and all eight directions of every frame
of every palette change with it. That is why doors has characters and no artist yet.

Pixel art rules this generator follows, because they are what make generated art look
deliberate instead of machine-made:

  1. A limited palette. Every colour is derived from three: skin, hair, garment.
     Each gets exactly three tones (shadow, base, light) and nothing in between.
  2. A one-pixel outline around the whole silhouette. It is the single trick that
     makes flat shapes read as sprites.
  3. Light from the upper left, always. Highlights on the same side of every part.
  4. No anti-aliasing, no gradients, no sub-pixel anything.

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
TROUSER = (52, 46, 62)
TROUSER_D = (38, 33, 46)
SHOE = (28, 24, 34)

# walk cycle: how far each leg swings, and the 1px body bob
STRIDE = [2, 0, -2, 0]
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


def draw_front(c, pal, bob, back=False, turn=0):
    """facing the camera (or away from it). turn shifts the head for the 3/4 views.

    Proportions matter more than detail at this size: head 7 wide, body 8, legs 3
    each with a gap, and the arm kept one pixel clear of the torso so the silhouette
    reads as a person instead of a smock.
    """
    skin, hair, shirt = pal["skin"], pal["hair"], pal["shirt"]
    y = bob
    cx = 12 + turn

    for lx, trouser in ((9, TROUSER), (13, TROUSER_D)):        # legs, with a gap between
        c.rect(lx, 23 + y, 3, 6, trouser)
        c.rect(lx, 29 + y, 3, 2, SHOE)

    c.rect(7, 17 + y, 1, 5, tone(shirt, 1.30))                 # lit arm, outside the torso
    c.rect(16, 17 + y, 1, 5, tone(shirt, 0.66))                # shaded arm

    c.rect(8, 16 + y, 8, 7, shirt)                             # body
    c.rect(8, 16 + y, 8, 1, tone(shirt, 1.20))                 # collar catches the light
    c.rect(15, 17 + y, 1, 5, tone(shirt, 0.74))                # shaded right edge
    c.rect(8, 22 + y, 8, 1, tone(shirt, 0.60))                 # belt line

    c.rect(11, 14 + y, 2, 2, skin)                             # neck
    c.disc(cx, 11 + y, 3.5, skin)                              # head

    if back:
        c.disc(cx, 11 + y, 3.5, hair)
        c.rect(cx - 3, 8 + y, 7, 4, hair)
        if pal["style"] == "long":
            c.rect(cx - 3, 11 + y, 7, 7, hair)
        return
    c.rect(cx - 3, 8 + y, 7, 3, hair)                          # hair, inside the head only
    c.rect(cx - 3, 11 + y, 7, 1, tone(skin, 0.86))             # brow shadow under the hair
    if turn == 0:
        c.px(cx - 2, 12 + y, (26, 22, 30))                     # two eyes, two pixels
        c.px(cx + 2, 12 + y, (26, 22, 30))
        c.px(cx, 14 + y, (150, 96, 92))                        # a mouth
    else:
        side = 1 if turn > 0 else -1                           # 3/4: one eye, hair biased
        c.rect(cx - 3 + (2 if side > 0 else 0), 11 + y, 5, 1, hair)
        c.px(cx + side * 2, 12 + y, (26, 22, 30))
        c.px(cx + side * 2, 14 + y, (150, 96, 92))
    if pal["style"] == "long":
        c.rect(cx - 4, 12 + y, 1, 7, hair)                     # long hair, outside the shoulder
        c.rect(cx + 3, 12 + y, 1, 6, hair)


def draw_side(c, pal, stride, bob, back=False):
    """a profile facing right; the caller mirrors it for the left-facing views."""
    skin, hair, shirt = pal["skin"], pal["hair"], pal["shirt"]
    y = bob

    # Legs keep their columns and the FEET do the walking: at this size, swinging two
    # 3px legs through each other just welds them into one block. Fixed legs with
    # moving boots reads as a march and never merges.
    c.rect(10, 23 + y, 2, 6, TROUSER)                          # back leg
    c.rect(9 - stride, 29 + y, 3, 2, SHOE)
    c.rect(13, 23 + y, 2, 6, TROUSER_D)                        # front leg
    c.rect(14 + stride, 29 + y, 3, 2, SHOE)

    # the near arm is a lighter strip ON the torso, because a profile hides the rest
    c.rect(9, 16 + y, 6, 7, shirt)                             # a narrower body in profile
    c.rect(9, 16 + y, 6, 1, tone(shirt, 1.20))
    c.rect(14, 17 + y, 1, 5, tone(shirt, 0.74))
    c.rect(9, 22 + y, 6, 1, tone(shirt, 0.60))
    c.rect(12 + stride, 17 + y, 2, 5, tone(shirt, 1.30))       # drawn last, so it shows

    c.rect(11, 14 + y, 2, 2, skin)                             # neck
    c.disc(12, 11 + y, 3.5, skin)                              # head

    if back:
        c.disc(12, 11 + y, 3.5, hair)
        c.rect(9, 8 + y, 6, 4, hair)
        if pal["style"] == "long":
            c.rect(9, 11 + y, 6, 7, hair)
        return
    c.rect(9, 8 + y, 5, 4, hair)                               # hair covers the back of the skull
    c.rect(9, 11 + y, 2, 3, hair)
    c.rect(9, 11 + y, 5, 1, tone(skin, 0.86))                  # brow shadow
    c.px(15, 12 + y, skin)                                     # one pixel of nose
    c.px(14, 12 + y, (26, 22, 30))                             # one eye
    c.px(15, 14 + y, (150, 96, 92))                            # mouth in profile
    if pal["style"] == "long":
        c.rect(8, 11 + y, 2, 8, hair)
    return c


def build_frame(pal, d, frame):
    """one sprite: which way it faces, and where in the walk cycle it is"""
    c = Canvas()
    walking = frame < WALK
    stride = STRIDE[frame % WALK] if walking else 0
    if walking:
        bob = BOB[frame % WALK]
    else:
        bob = IDLE_BOB[(frame - WALK) % IDLE]

    if d == 2:
        draw_front(c, pal, bob)
    elif d == 6:
        draw_front(c, pal, bob, back=True)
    elif d == 0:
        draw_side(c, pal, stride, bob)
    elif d == 4:
        c = draw_side(c, pal, stride, bob).mirrored()
    elif d == 1:
        draw_front(c, pal, bob, turn=1)
    elif d == 3:
        draw_front(c, pal, bob, turn=-1)
    elif d == 7:
        draw_front(c, pal, bob, back=True, turn=1)
    elif d == 5:
        draw_front(c, pal, bob, back=True, turn=-1)

    c.outline()
    return c


def main():
    ap = argparse.ArgumentParser(description="draw the doors characters as pixel art")
    ap.add_argument("--sheet", action="store_true", help="also write a contact sheet")
    args = ap.parse_args()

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
