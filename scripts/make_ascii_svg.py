"""Turn a cartoon avatar (dark lines on white) into an animated ASCII SVG.

Run locally only when the avatar changes; needs pillow and numpy:
    python scripts/make_ascii_svg.py avatar.png portrait.svg
"""
import sys
from html import escape
from itertools import groupby

import numpy as np
from PIL import Image, ImageFilter

RAMP = " .:-=+*cs#%@"
COLS, ROWS = 160, 87
W, H = 430, 430
PAD, TOP, BOTTOM = 12, 40, 14
ROW_DELAY, ROW_TIME = 0.035, 0.4
# Tuning: share of the drawing's height kept, brightness below which areas fill
# in, contrast of that fill, strength of thin lines, overall strength.
KEEP, FILL, GAMMA, LINES, GAIN = 0.86, 0.22, 1.6, 8.0, 1.5
SHADES = ["#59636e", "#7d8590", "#9da7b3", "#e6edf3"]

NBSP = "\u00a0"  # plain spaces get collapsed, which distorts the rows


def shaded(text):
    """Colour runs of glyphs by density, which adds depth beyond the glyphs."""
    runs = groupby(text, key=lambda c: RAMP.index(c) * len(SHADES) // len(RAMP))
    return "".join(f'<tspan fill="{SHADES[k]}">{escape("".join(g)).replace(" ", NBSP)}</tspan>' for k, g in runs)


def main(source, out):
    # The green channel separates lips and skin better than plain grey.
    img = Image.open(source).convert("RGB").getchannel("G")
    # Crop to the drawing, then pad to the aspect ratio of the text area.
    th, tw = H - TOP - BOTTOM, W - 2 * PAD
    x0, y0, x1, y1 = img.point(lambda v: 255 * (v < 200)).getbbox()
    y1 = y0 + (y1 - y0) * KEEP
    height = max(y1 - y0, (x1 - x0) * th / tw)
    width = height * tw / th
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = tuple(round(v) for v in (cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2))
    canvas = Image.new("L", (box[2] - box[0], box[3] - box[1]), 255)
    canvas.paste(img, (-box[0], -box[1]))

    big = canvas.resize((COLS * 6, ROWS * 10), Image.LANCZOS)
    # Outlines are black and hair is dark grey, so darkness gives both. Thin or
    # pale features (nose, lips, teeth) come from contrast with their surroundings.
    g = np.asarray(big) / 255.0
    around = np.asarray(big.filter(ImageFilter.GaussianBlur(COLS / 14))) / 255.0
    dark = np.clip((FILL - g) / FILL, 0, 1) ** GAMMA
    lines = np.clip((around - g - 0.05) * LINES, 0, 1) * (g > FILL * 0.8)
    ink = Image.fromarray((np.maximum(dark, lines) * 255).astype("uint8"))
    ink = np.clip(np.asarray(ink.resize((COLS, ROWS), Image.BOX)) / 255.0 * GAIN, 0, 1)
    idx = np.clip(ink * len(RAMP), 0, len(RAMP) - 1).astype(int)

    lh, cw = th / ROWS, tw / COLS
    clips, rows = [], []
    for r in range(ROWS):
        text = "".join(RAMP[i] for i in idx[r]).rstrip()
        body = text.lstrip()
        if not body:
            continue
        x, length = PAD + (len(text) - len(body)) * cw, len(body) * cw
        y, t = TOP + r * lh, r * ROW_DELAY
        clips.append(
            f'<clipPath id="r{r}"><rect x="{x:.1f}" y="{y:.1f}" width="{length:.1f}" height="{lh + 1:.1f}">'
            f'<animate attributeName="width" values="0;0;{length:.1f}" keyTimes="0;{t / (t + ROW_TIME):.4f};1" '
            f'dur="{t + ROW_TIME:.2f}s"/></rect></clipPath>')
        rows.append(
            f'<text x="{x:.1f}" y="{y + lh * 0.8:.1f}" textLength="{length:.1f}" '
            f'lengthAdjust="spacingAndGlyphs" clip-path="url(#r{r})">{shaded(body)}</text>')
    dots = "".join(f'<circle cx="{16 + i * 13}" cy="15" r="4" fill="{c}"/>'
                   for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="ASCII portrait of Gia Bao Vu">'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#0d1117" stroke="#21262d"/>'
        f'<path d="M0 30H{W}" stroke="#21262d"/>{dots}'
        f'<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">'
        f'<text x="{W / 2}" y="19" text-anchor="middle" font-size="11" fill="#8b949e">portrait.txt</text>'
        f'<defs>{"".join(clips)}</defs>'
        f'<g font-size="{lh:.1f}">{"".join(rows)}</g></g></svg>')
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main(*sys.argv[1:3])
