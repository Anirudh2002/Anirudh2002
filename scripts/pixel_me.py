"""Turns my photo into an 8-bit pixel portrait panel that matches the other dark panels.

Usage: python3 scripts/pixel_me.py <photo.png> <output.svg> [--accent "#d7ff3c"]

The photo needs a transparent background. It gets cropped to head and shoulders, shrunk to a
small grid, squeezed into a tiny colour palette and drawn as SVG squares. The rows load in
top to bottom like an old game sprite, then he bobs a little and a scanline keeps sweeping.
"""
import sys

from PIL import Image

COLS = 72             # pixels across the portrait
CELL = 5              # size of one pixel on screen
COLOURS = 40          # palette size
ACCENT = "#d7ff3c"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'


def sprite(path):
    im = Image.open(path).convert("RGBA")
    bbox = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    im = im.crop(bbox)
    w, h = im.size
    im = im.crop((int(w * 0.18), 0, int(w * 0.82), int(h * 0.33)))  # head and shoulders
    # a touch more contrast and colour so the face reads at sprite size
    from PIL import ImageEnhance
    from PIL import ImageFilter
    base = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=3, percent=140, threshold=2))
    rgb_part = ImageEnhance.Contrast(base).enhance(1.1)
    rgb_part.putalpha(im.getchannel("A"))
    im = rgb_part
    rows = round(COLS * im.height / im.width)
    small = im.resize((COLS, rows), Image.BOX)
    alpha = small.getchannel("A")
    rgb = small.convert("RGB").quantize(COLOURS, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    grid = []
    for y in range(rows):
        row = []
        for x in range(COLS):
            row.append(None if alpha.getpixel((x, y)) < 110 else "#%02x%02x%02x" % rgb.getpixel((x, y)))
        grid.append(row)
    return grid


def render(grid, accent):
    # trim empty columns so the sprite sits in the middle of the panel
    used = [x for x in range(len(grid[0])) if any(r[x] for r in grid)]
    grid = [r[used[0]:used[-1] + 1] for r in grid]
    rows, cols = len(grid), len(grid[0])
    sw, sh = cols * CELL, rows * CELL
    W, H = max(sw + 120, 440), sh + 150
    ox, oy = (W - sw) // 2, 78
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pixel art portrait of me">',
         '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161c4e"/><stop offset=".55" stop-color="#0b1030"/><stop offset="1" stop-color="#060a16"/></linearGradient>'
         '<pattern id="pd" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#ffffff" fill-opacity=".06"/></pattern>'
         f'<radialGradient id="halo"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}" stop-opacity=".07"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></linearGradient>'
         f'<clipPath id="pc"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         f'<g clip-path="url(#pc)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#pd)"/>',
         f'<circle cx="{W / 2}" cy="{oy + sh * .45}" r="{sw * .62}" fill="url(#halo)"/>',
         f'<text x="28" y="42" {MONO} font-size="15" font-weight="600" fill="{accent}">~/me</text>',
         f'<text x="{W - 28}" y="42" {MONO} font-size="12" fill="#9aa0c4" text-anchor="end">8-bit edition</text>']

    # the sprite: one <rect> per run of same coloured pixels in a row
    o.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="2.4s" begin="2.2s" repeatCount="indefinite"/>')
    for y, row in enumerate(grid):
        begin = 0.2 + y * 0.025
        o.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{begin:.2f}s" fill="freeze"/>')
        x = 0
        while x < cols:
            c = row[x]
            if c is None:
                x += 1
                continue
            run = 1
            while x + run < cols and row[x + run] == c:
                run += 1
            o.append(f'<rect x="{ox + x * CELL}" y="{oy + y * CELL}" width="{run * CELL}" height="{CELL}" fill="{c}"/>')
            x += run
        o.append('</g>')
    o.append('</g>')

    # scanline sweeping over the sprite, and a pixel floor
    o.append(f'<rect x="{ox - 10}" y="{oy}" width="{sw + 20}" height="14" fill="url(#scan)" opacity=".0">'
             f'<animate attributeName="y" values="{oy - 26};{oy + sh}" dur="3.2s" begin="2.4s" repeatCount="indefinite"/>'
             f'<set attributeName="opacity" to="1" begin="2.4s"/></rect>')
    fy = oy + sh + 6
    for i in range(0, sw + 40, 12):
        o.append(f'<rect x="{ox - 20 + i}" y="{fy}" width="8" height="4" fill="{accent}" opacity=".5">'
                 f'<animate attributeName="opacity" values=".15;.6;.15" dur="1.6s" begin="{i % 96 / 96:.2f}s" repeatCount="indefinite"/></rect>')

    o.append(f'<text x="{W / 2}" y="{H - 30}" {MONO} font-size="14" font-weight="700" fill="#ffffff" text-anchor="middle">PLAYER 1 <tspan fill="{accent}">READY</tspan>'
             f'<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;.6;.8;1" dur="1.4s" repeatCount="indefinite"/></text>')
    o.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>')
    return "".join(o)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--accent" in args:
        i = args.index("--accent")
        ACCENT = args[i + 1]
        del args[i:i + 2]
    src, out = args[0], args[1]
    with open(out, "w") as f:
        f.write(render(sprite(src), ACCENT))
    print(f"wrote {out}")
