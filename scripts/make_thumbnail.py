#!/usr/bin/env python3
"""Build a 1280x720 YouTube thumbnail from a video frame + bold Czech hook text.

Part of the "Podcast Publishing Package" workflow (see CLAUDE.md).
Requires Pillow (install into a local venv: `python3 -m venv venv &&
venv/bin/pip install Pillow`), then run with `venv/bin/python`.

Extract candidate frames first with fast-seek, pick the strongest, then edit the
CONFIG block below and run:  venv/bin/python scripts/make_thumbnail.py out.jpg
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

# ─────────────────────────── CONFIG (edit per episode) ───────────────────────────
SRC = "frame.jpg"            # chosen full-res frame (the thumbnail base)
SRC_CROP = None              # (l, t, r, b) crop box on SRC before scaling, or None
GRADE = dict(color=1.26, contrast=1.16, brightness=1.07, sharpness=1.18)

KICKER = "SRNČÍ ZÁCHRANKA"   # small line above the hook (or "" to omit)
LINES = [                    # 1-3 hook lines: (text, font_px, color)
    ("ZACHRAŇUJE",    120, "white"),
    ("SRNČATA",       178, "white"),
    ("PŘED SEKAČKOU",  90, "yellow"),
]
TEXT_X = 58
TEXT_TOP = 148

LOGO_SRC = None              # optional frame to crop a logo/prop from, or None
LOGO_CROP = (0, 0, 0, 0)     # (l, t, r, b) crop box on LOGO_SRC
LOGO_CORNER = "br"           # br / bl — which corner the logo badge sits in

IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
ARIALBLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
YELLOW = (255, 224, 77)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
W, H = 1280, 720
# ────────────────────────────────────────────────────────────────────────────────

COLORS = {"white": WHITE, "yellow": YELLOW, "black": BLACK}


def grade(im):
    im = ImageEnhance.Color(im).enhance(GRADE["color"])
    im = ImageEnhance.Contrast(im).enhance(GRADE["contrast"])
    im = ImageEnhance.Brightness(im).enhance(GRADE["brightness"])
    im = ImageEnhance.Sharpness(im).enhance(GRADE["sharpness"])
    return im


def scrim(im):
    black = Image.new("RGB", (W, H), BLACK)
    g = Image.new("L", (W, 1), 0)
    for x in range(W):
        t = max(0.0, 1.0 - x / 860.0)
        g.putpixel((x, 0), int(232 * (t ** 1.12)))
    im.paste(black, (0, 0), g.resize((W, H)))
    for span, strength, top in ((200, 120, True), (240, 140, False)):
        col = Image.new("L", (1, H), 0)
        for y in range(H):
            if top:
                v = max(0.0, 1.0 - y / span)
            else:
                v = max(0.0, (y - (H - span)) / span) ** 1.3
            col.putpixel((0, y), int(strength * v))
        im.paste(black, (0, 0), col.resize((W, H)))
    return im


def line(d, xy, text, font, fill, stroke):
    x, y = xy
    d.text((x + 5, y + 6), text, font=font, fill=BLACK,
           stroke_width=stroke, stroke_fill=BLACK)
    d.text((x, y), text, font=font, fill=fill,
           stroke_width=stroke, stroke_fill=BLACK)


def rounded(im, rad):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, *im.size], radius=rad, fill=255)
    im.putalpha(m)
    return im


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "thumbnail.jpg"

    src = Image.open(SRC).convert("RGB")
    if SRC_CROP:
        src = src.crop(SRC_CROP)
    base = grade(src.resize((W, H), Image.LANCZOS))
    base = scrim(base)
    d = ImageDraw.Draw(base)

    y = 66
    if KICKER:
        fk = ImageFont.truetype(ARIALBLACK, 34)
        d.text((TEXT_X + 3, y + 3), KICKER, font=fk, fill=BLACK)
        d.text((TEXT_X, y), KICKER, font=fk, fill=YELLOW)

    y = TEXT_TOP
    for text, px, cname in LINES:
        f = ImageFont.truetype(IMPACT, px)
        line(d, (TEXT_X, y), text, f, COLORS[cname], max(5, round(px * 0.06)))
        y += int(px * 1.03)

    if LOGO_SRC:
        card = Image.open(LOGO_SRC).convert("RGB").crop(LOGO_CROP)
        card = ImageEnhance.Brightness(card).enhance(1.18)
        card = ImageEnhance.Contrast(card).enhance(1.06)
        bw = 156
        bh = int(card.height * bw / card.width)
        card = card.resize((bw, bh), Image.LANCZOS)
        frame = Image.new("RGB", (bw + 14, bh + 14), WHITE)
        frame.paste(card, (7, 7))
        frame = rounded(frame, 16)
        sh = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([0, 0, *frame.size], radius=16,
                                             fill=(0, 0, 0, 160))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        bx = (W - bw - 44) if LOGO_CORNER == "br" else TEXT_X
        by = H - bh - 40
        base.paste(sh, (bx + 5, by + 8), sh)
        base.paste(frame, (bx, by), frame)

    q = 92
    base.save(out, quality=q)
    # keep under YouTube's 2 MB limit
    import os
    while os.path.getsize(out) > 2_000_000 and q > 60:
        q -= 6
        base.save(out, quality=q)
    print("saved", out, base.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
