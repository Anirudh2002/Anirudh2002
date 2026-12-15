"""Turn source-prepped.png into a self typing, one colour ASCII portrait.

  python scripts/make_ascii_svg.py            # uses source-prepped.png
  python scripts/make_ascii_svg.py --helix    # DNA helix placeholder, no photo needed

Each row is revealed by a clip that wipes left to right with a little block
cursor riding the edge. It prints once and then freezes.
"""

import math
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAMP = " .`:-=+*cs#%@"  # bright (sparse) to dark (dense), leading space clears the background
COLS, ROWS = 70, 50
FONT, LINE_H, CHAR_W = 9.2, 10.2, 5.25
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"


def from_photo(path):
    from PIL import Image, ImageOps

    img = Image.open(path).convert("L")
    # characters are about twice as tall as they are wide, so squash the height
    ratio = img.height / img.width
    rows = min(ROWS, int(COLS * ratio * CHAR_W / LINE_H))
    img = ImageOps.autocontrast(img.resize((COLS, rows)))
    px = img.load()
    lines = []
    for y in range(rows):
        row = ""
        for x in range(COLS):
            v = px[x, y] / 255
            row += RAMP[int((1 - v) * (len(RAMP) - 1) + 0.5)]
        lines.append(row.rstrip())
    return lines


def helix():
    # bigger glyphs for the placeholder, a photo needs the finer grid
    global COLS, FONT, LINE_H, CHAR_W
    COLS, FONT, LINE_H, CHAR_W = 40, 14, 16.4, 8.43
    lines = []
    for y in range(31):
        a = y * 0.36
        x1 = int(COLS / 2 + 14 * math.sin(a))
        x2 = int(COLS / 2 - 14 * math.sin(a))
        row = [" "] * COLS
        lo, hi = sorted((x1, x2))
        if y % 2 == 0:
            for x in range(lo + 2, hi - 1):
                row[x] = "-" if y % 4 else "="
        near = math.cos(a) > 0
        for x, dense in ((x1, near), (x2, not near)):
            for dx, ch in ((-1, "%" if dense else ":"), (0, "@" if dense else "c"), (1, "#" if dense else "+")):
                if 0 <= x + dx < COLS:
                    row[x + dx] = ch
        lines.append("".join(row).rstrip())
    return lines


def main():
    lines = helix() if "--helix" in sys.argv or not os.path.exists("source-prepped.png") else from_photo("source-prepped.png")
    w = int(COLS * CHAR_W + 36)
    h = int(len(lines) * LINE_H + 36)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="#30363d"/>',
        f'<g font-family="{MONO}" font-size="{FONT}" fill="#c9d1d9">',
    ]
    for i, row in enumerate(lines):
        if not row.strip():
            continue
        y = 22 + i * LINE_H
        begin, dur = i * 0.06, 0.3
        width = len(row) * CHAR_W + 4
        out.append(
            f'<clipPath id="r{i}"><rect x="18" y="{y - FONT:.1f}" height="{LINE_H + 1:.1f}" width="0">'
            f'<animate attributeName="width" from="0" to="{width:.1f}" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/></rect></clipPath>'
            f'<text x="18" y="{y:.1f}" clip-path="url(#r{i})" xml:space="preserve">{escape(row)}</text>'
            f'<rect y="{y - FONT:.1f}" width="{CHAR_W:.1f}" height="{FONT + 1:.1f}" fill="#39d353" opacity="0">'
            f'<animate attributeName="x" from="18" to="{18 + width:.1f}" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'
            f'<set attributeName="opacity" to="1" begin="{begin:.2f}s"/>'
            f'<set attributeName="opacity" to="0" begin="{begin + dur:.2f}s"/></rect>'
        )
    out.append("</g></svg>")
    with open(os.path.join(ROOT, "ascii-portrait.svg"), "w") as f:
        f.write("".join(out))
    print(f"wrote ascii-portrait.svg ({len(lines)} rows)")


if __name__ == "__main__":
    main()
