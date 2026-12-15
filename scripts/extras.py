"""My own touches on top of the standard profile build.

Usage: python3 scripts/extras.py <path to build.py folder> profile.json .

Runs after build.py. It redraws the hero, about panel and project cards with extra red and
yellow, draws the wide "~/me" panel (real photo plus quick facts), draws the tools panel as
grouped chips, and puts both panels into README.md.
"""
import base64
import io
import json
import pathlib
import sys
import textwrap

RED, YELLOW = "#8b6cff", "#d7ff3c"  # violet and lime, the original theme colours


def load_build(folder):
    sys.path.insert(0, str(folder))
    import build  # noqa: E402  (the pinned github-profile-alive builder)
    return build


def terminal(b, A, commands):
    """A tiny terminal: window bar, a prompt, and commands that type out, pause and erase in turn."""
    MONO = b.MONO
    fs, ch = 22, 13.3          # font size and monospace glyph width
    prompt = "anirudh ~ $"
    px, py = 64, 104           # prompt baseline
    cx = px + len(prompt) * ch + 14
    slot = 5.0
    T = slot * len(commands)
    defs, texts = "", ""
    cur_k, cur_v = [], []
    for i, cmd in enumerate(commands):
        w = len(cmd) * ch
        s0 = i / len(commands)
        f = lambda t: s0 + t / len(commands)          # slot-relative time -> 0..1
        k = [0, f(.06), f(.45), f(.82), f(.94), 1]
        defs += (f'<clipPath id="ty{i}"><rect x="{cx - 2}" y="{py - 26}" height="36" width="0">'
                 f'<animate attributeName="width" values="0;0;{w + 4:.0f};{w + 4:.0f};0;0" keyTimes="{";".join(f"{x:.4f}" for x in k)}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>')
        texts += f'<text x="{cx}" y="{py}" fill="#e8e8ef" clip-path="url(#ty{i})">{b.esc(cmd)}</text>'
        cur_k += [f(.06), f(.45), f(.82), f(.94)]
        cur_v += [cx, cx + w + 3, cx + w + 3, cx]
    kk = [0] + cur_k + [1]
    vv = [cx] + cur_v + [cx]
    # keyTimes must be strictly increasing
    pairs = sorted(dict(zip(kk, vv)).items())
    ktimes = ";".join(f"{k:.4f}" for k, _ in pairs)
    xs = ";".join(f"{v:.1f}" for _, v in pairs)
    dots = "".join(f'<circle cx="{px + 6 + i * 20}" cy="52" r="6" fill="{c}" fill-opacity=".85"/>' for i, c in enumerate([A, b.CYAN, b.VIOLET]))
    body = (f'{dots}<text x="{px + 70}" y="57" {MONO} font-size="14" fill="#8f9bc4">zsh · anirudh@liverpool</text>'
            f'<line x1="{px}" y1="72" x2="{px + 560}" y2="72" stroke="#ffffff" stroke-opacity=".08"/>'
            f'<g {MONO} font-size="{fs}"><text x="{px}" y="{py}"><tspan fill="{A}">anirudh</tspan><tspan fill="{b.CYAN}"> ~</tspan><tspan fill="#e8e8ef"> $</tspan></text>{texts}'
            f'<rect x="{cx}" y="{py - 20}" width="11" height="24" fill="{A}">'
            f'<animate attributeName="x" values="{xs}" keyTimes="{ktimes}" dur="{T}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g>')
    return defs, body


def hero(b, p, A):
    W, H = 1200, 400
    name = p["name"]
    ns = b.fit(name, 92, 800, .58)
    roles = " / ".join(p["roles"])
    rs = b.fit(roles, 29, 860, .5)
    seps = [YELLOW, RED]
    role_svg = b.esc(p["roles"][0])
    for i, r in enumerate(p["roles"][1:]):
        role_svg += f' <tspan fill="{seps[i % 2]}">/</tspan> ' + b.esc(r)
    rings = ""
    for i, (r, dur, c) in enumerate([(70, 14, A), (112, 22, RED), (154, 30, YELLOW), (196, 40, b.CYAN)]):
        dash = ' stroke-dasharray="3 9"' if i % 2 else ""
        rings += (f'<g><circle r="{r}" fill="none" stroke="#ffffff" stroke-opacity=".14" stroke-width="1.4"{dash}/>'
                  f'<circle cx="{r}" cy="0" r="{7 - i}" fill="{c}"><animate attributeName="opacity" values="1;.45;1" dur="2.4s" repeatCount="indefinite" begin="{i * .4}s"/></circle>'
                  f'<animateTransform attributeName="transform" type="rotate" from="{i * 70} 0 0" to="{i * 70 + (360 if i % 2 == 0 else -360)} 0 0" dur="{dur}s" repeatCount="indefinite"/></g>')
    chips, x = "", 64
    for k, chip in enumerate(p.get("chips", [])[:2]):
        w = round(len(chip) * 10.6 + (44 if k == 0 else 66))
        if k == 0:
            chips += (f'<rect x="{x}" y="300" width="{w}" height="44" rx="22" fill="{YELLOW}"/>'
                      f'<text x="{x + w / 2}" y="328" text-anchor="middle" fill="#111" font-weight="700">{b.esc(chip)}</text>')
        else:
            chips += (f'<rect x="{x}" y="300" width="{w}" height="44" rx="22" fill="{RED}" fill-opacity=".1" stroke="{RED}" stroke-opacity=".7"/>'
                      f'<circle cx="{x + 24}" cy="322" r="6" fill="#3ddc84"><animate attributeName="r" values="6;9;6" dur="1.6s" repeatCount="indefinite"/></circle>'
                      f'<text x="{x + 40}" y="328" fill="#ffffff">{b.esc(chip)}</text>')
        x += w + 14
    tdefs, tbody = terminal(b, A, p.get("commands") or ["whoami"])
    MONO, esc = b.MONO, b.esc
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(name)}. {esc(roles)}.">
{b.FONTS}<defs>{b.BG}{b.BLUR}<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#ffffff" fill-opacity=".09"/></pattern>
<linearGradient id="name" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#ffffff"/>
<stop offset=".55" stop-color="{YELLOW}"><animate attributeName="offset" values="-.2;1.2" dur="4.5s" repeatCount="indefinite"/></stop>
<stop offset=".6" stop-color="{RED}"><animate attributeName="offset" values="-.15;1.25" dur="4.5s" repeatCount="indefinite"/></stop>
<stop offset=".68" stop-color="#ffffff"><animate attributeName="offset" values="-.1;1.3" dur="4.5s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#ffffff"/></linearGradient>
<linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{YELLOW}"><animate attributeName="stop-color" values="{YELLOW};{RED};{YELLOW}" dur="3s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="{RED}"><animate attributeName="stop-color" values="{RED};{YELLOW};{RED}" dur="3s" repeatCount="indefinite"/></stop></linearGradient>
{tdefs}</defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>
{b.blob(180, 60, 170, b.VIOLET, 60, 40, 11)}{b.blob(980, 330, 190, "#1aa6c4", -70, -30, 13)}{b.blob(560, 430, 140, YELLOW, 50, -50, 9)}{b.blob(1150, 40, 130, RED, -40, 30, 10)}
<rect width="{W}" height="{H}" fill="url(#dots)"/>
{tbody}
<text x="60" y="208" class="sg" font-size="{ns}" letter-spacing="-2" fill="url(#name)">{esc(name)}</text>
<rect x="64" y="226" width="120" height="4" rx="2" fill="url(#rule)"/>
<text x="64" y="270" class="sg5" font-size="{rs}" fill="#c9c9d3">{role_svg}</text>
<g class="in" font-size="19">{chips}</g>
<g transform="translate(1000 205)">{rings}<circle r="26" fill="{A}"/><text y="8" text-anchor="middle" {MONO} font-size="20" fill="#111">&lt;/&gt;</text></g></g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>"""


def about(b, p, A):
    svg, label = b.about(p, A)
    # yellow to red underline, a red glow in the corner, yellow "Right now"
    svg = svg.replace("<defs>", f'<defs><linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{YELLOW}"><animate attributeName="stop-color" values="{YELLOW};{RED};{YELLOW}" dur="3s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="{RED}"><animate attributeName="stop-color" values="{RED};{YELLOW};{RED}" dur="3s" repeatCount="indefinite"/></stop></linearGradient>', 1)
    svg = svg.replace(f'width="64" height="4" rx="2" fill="{A}"', 'width="64" height="4" rx="2" fill="url(#rule)"', 1)
    svg = svg.replace('<tspan font-weight="700">Right now:</tspan>', f'<tspan font-weight="700" fill="{YELLOW}">Right now:</tspan>')
    svg = svg.replace('fill="url(#pd)"/>', f'fill="url(#pd)"/>{b.blob(80, 20, 110, RED, 30, 20, 11)}', 1)
    return svg, label


def me_panel(b, p, photo, A):
    from PIL import Image, ImageOps
    W, H = 1200, 560
    PW, PH = 380, 470
    im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
    im = ImageOps.fit(im, (PW * 2, PH * 2), Image.LANCZOS, centering=(0.5, 0.3))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90, optimize=True, progressive=True)
    data = base64.b64encode(buf.getvalue()).decode()
    ox, oy = 44, 60
    facts = p.get("facts", [])
    rows = ""
    tx, ty, step = ox + PW + 70, 150, 50
    for i, (k, v) in enumerate(facts):
        c = [YELLOW, RED][i % 2]
        d = .4 + i * .18
        rows += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{d:.2f}s" dur=".5s" fill="freeze"/>'
                 f'<text x="{tx}" y="{ty + i * step}" {b.MONO} font-size="19" fill="{c}">{b.esc(k)}'
                 f'<animate attributeName="fill" values="{c};{[RED, YELLOW][i % 2]};{c}" dur="4s" begin="-{i * .5:.1f}s" repeatCount="indefinite"/></text>'
                 f'<text x="{tx + 200}" y="{ty + i * step}" class="in" font-size="21" fill="#ffffff">{b.esc(v)}</text></g>')
    cur_y = ty + len(facts) * step
    body = (f'<defs><linearGradient id="frame" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="{RED}"/><animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="5s" repeatCount="indefinite"/></linearGradient>'
            f'<clipPath id="ph"><rect x="{ox}" y="{oy}" width="{PW}" height="{PH}" rx="16"/></clipPath></defs>'
            + b.blob(ox + PW / 2, oy + PH / 2, 190, YELLOW, 20, -20, 10) + b.blob(1120, 520, 150, RED, -30, -20, 12) + b.blob(900, 60, 140, b.VIOLET, -20, 30, 13)
            + f'<image x="{ox}" y="{oy}" width="{PW}" height="{PH}" clip-path="url(#ph)" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{data}"/>'
            f'<rect x="{ox}" y="{oy}" width="{PW}" height="{PH}" rx="16" fill="none" stroke="url(#frame)" stroke-width="3"/>'
            f'<text x="{tx}" y="{ty - 58}" {b.MONO} font-size="22" fill="#e8e8ef"><tspan fill="{A}">~ $</tspan> cat about_me.txt</text>'
            f'<rect x="{tx}" y="{ty - 38}" width="140" height="3" rx="1.5" fill="url(#frame)"/>'
            + rows
            + f'<text x="{tx}" y="{cur_y}" {b.MONO} font-size="22" fill="{A}">~ $</text>'
            f'<rect x="{tx + 52}" y="{cur_y - 19}" width="12" height="24" fill="{A}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
            f'<text x="{W - 34}" y="44" class="in" font-size="15" fill="#9aa0c4" text-anchor="end">hello, world</text>')
    label = "Photo of " + p["name"] + ". " + ". ".join(f"{k}: {v}" for k, v in facts)
    svg = b.panel(W, H, "", body, label, A)
    return svg.replace("<defs>", "<defs>", 1), label


def cycle(c, k):
    """A colour loop that starts at c and passes through red, yellow and cyan."""
    pal = [YELLOW, "#3de0ff", RED, "#1aa6c4"]
    return ";".join([c] + pal[k % 4:] + pal[:k % 4] + [c])


def tools_panel(b, groups, A):
    W = 1200
    colours = [YELLOW, b.CYAN, RED, "#1aa6c4", YELLOW]
    x0, y, rowh = 34, 110, 62
    out, labels = "", []
    for gi, g in enumerate(groups):
        c = colours[gi % len(colours)]
        out += (f'<circle cx="{x0 + 8}" cy="{y - 6}" r="7" fill="{c}"><animate attributeName="opacity" values="1;.4;1" dur="2s" begin="{gi * .3}s" repeatCount="indefinite"/>'
                f'<animate attributeName="fill" values="{cycle(c, gi)}" dur="6s" begin="-{gi:.1f}s" repeatCount="indefinite"/></circle>'
                f'<text x="{x0 + 26}" y="{y}" {b.MONO} font-size="15" fill="#9aa0c4">{b.esc(g["name"].upper())}</text>')
        x = x0 + 230
        for ti, t in enumerate(g["items"]):
            label = t.upper()
            w = round(len(label) * 10.2 + 34)
            if x + w > W - 34:
                y += 50
                x = x0 + 230
            d = .2 + gi * .25 + ti * .06
            cyc = cycle(c, gi * 4 + ti)
            out += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{d:.2f}s" dur=".4s" fill="freeze"/>'
                    f'<rect x="{x}" y="{y - 26}" width="{w}" height="38" rx="19" fill="{c}" fill-opacity=".08" stroke="{c}" stroke-opacity=".8" stroke-width="1.6">'
                    f'<animate attributeName="stroke" values="{cyc}" dur="6s" begin="-{(gi * 4 + ti) * .35:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="fill" values="{cyc}" dur="6s" begin="-{(gi * 4 + ti) * .35:.2f}s" repeatCount="indefinite"/></rect>'
                    f'<text x="{x + w / 2}" y="{y - 1}" text-anchor="middle" {b.MONO} font-size="16" fill="#ffffff">{b.esc(label)}</text></g>')
            x += w + 12
        labels.append(f'{g["name"]}: {", ".join(g["items"])}')
        y += rowh
    H = y + 6
    body = (f'<text x="34" y="52" {b.MONO} font-size="15" fill="{A}">~/tools</text>'
            f'<text x="{W - 34}" y="52" class="in" font-size="15" fill="#9aa0c4" text-anchor="end">what I build with</text>'
            + b.blob(1100, H, 150, RED, -30, -20, 12) + b.blob(80, H, 120, YELLOW, 30, -20, 10) + out)
    label = "Tools I use. " + ". ".join(labels)
    return b.panel(W, H, "", body, label, A), label


def star(r, cx=0, cy=0):
    import math
    pts = []
    for k in range(10):
        rad = r if k % 2 == 0 else r * .45
        a = -math.pi / 2 + k * math.pi / 5
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return " ".join(pts)


def trajectory_panel(b, steps, A):
    """BE -> MSc -> the team that hires me -> the dream, with a boy running after the dream."""
    import runner
    runner.ACCENT = A
    W, H = 1200, 380
    x0, x1, py = 165, 1040, 240
    n = len(steps)
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    cols = [b.VIOLET, b.CYAN, YELLOW, b.CYAN]
    T = 10.0  # one run, in seconds
    reach = next((i for i, st in enumerate(steps) if st.get("here")), 0)  # the "you are here" stop
    stops = [xs[i] for i in range(reach + 1)]
    if reach + 1 < n:
        stops.append(xs[reach] + .75 * (xs[reach + 1] - xs[reach]))
    kt, xv, t = [0.0], [stops[0]], 0.0
    for i in range(1, len(stops)):
        t += .1
        kt.append(t); xv.append(stops[i - 1])
        t += .3
        kt.append(t); xv.append(stops[i])
    kt.append(t + .45); xv.append(stops[-1])
    kts = ";".join(f"{k / kt[-1]:.4f}" for k in kt)
    move = ";".join(f"{x:.1f} {py - 38}" for x in xv)
    trail = ";".join(f"{x - x0:.1f}" for x in xv)

    o = [f'<defs><linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="{b.VIOLET}"/><stop offset=".45" stop-color="{b.CYAN}"/>'
         f'<stop offset="1" stop-color="{YELLOW}"/></linearGradient>'
         f'<radialGradient id="dream"><stop offset="0" stop-color="{YELLOW}" stop-opacity=".8"/><stop offset=".5" stop-color="{b.CYAN}" stop-opacity=".3"/><stop offset="1" stop-color="{b.CYAN}" stop-opacity="0"/></radialGradient></defs>',
         b.blob(150, 360, 130, b.VIOLET, 30, -20, 12), b.blob(1100, 60, 150, RED, -30, 30, 11), b.blob(760, 380, 120, YELLOW, 20, -30, 10),
         f'<text x="34" y="52" {b.MONO} font-size="15" fill="{A}">~/trajectory</text>',
         f'<text x="{W - 34}" y="52" {b.MONO} font-size="14" fill="#9aa0c4" text-anchor="end">// {b.esc(" -> ".join(s["short"] for s in steps))}</text>',
         # the road, then the lit trail behind the boy
         f'<line x1="{x0}" y1="{py}" x2="{xs[-1] + 40}" y2="{py}" stroke="#ffffff" stroke-opacity=".22" stroke-width="3" stroke-dasharray="10 10">'
         f'<animate attributeName="stroke-dashoffset" values="0;-40" dur="1.2s" repeatCount="indefinite"/></line>',
         f'<rect x="{x0}" y="{py - 2.5}" height="5" rx="2.5" width="0" fill="url(#trail)">'
         f'<animate attributeName="width" values="{trail}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/></rect>']
    for i, (s, x) in enumerate(zip(steps, xs)):
        c = cols[i % 4]
        last = i == n - 1
        if last:
            o.append(f'<g><circle cx="{x}" cy="{py - 34}" r="62" fill="url(#dream)"><animate attributeName="r" values="52;66;52" dur="2.4s" repeatCount="indefinite"/></circle>'
                     f'<polygon points="{star(24, x, py - 34)}" fill="{YELLOW}" stroke="{b.CYAN}" stroke-width="2.5">'
                     f'<animate attributeName="fill" values="{YELLOW};{b.CYAN};{YELLOW}" dur="3s" repeatCount="indefinite"/></polygon>'
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="2.4s" repeatCount="indefinite"/></g>')
        else:
            o.append(f'<circle cx="{x}" cy="{py}" r="15" fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="2">'
                     f'<animate attributeName="r" values="11;19;11" dur="2s" begin="{i * .4}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="stroke-opacity" values=".7;0;.7" dur="2s" begin="{i * .4}s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{x}" cy="{py}" r="10" fill="#0b1030" stroke="{c}" stroke-width="4"/>')
        if s.get("here"):
            o.append(f'<g><rect x="{x - 52}" y="{py - 150}" width="104" height="26" rx="13" fill="{b.CYAN}" fill-opacity=".14" stroke="{b.CYAN}" stroke-opacity=".7"/>'
                     f'<text x="{x}" y="{py - 132}" text-anchor="middle" {b.MONO} font-size="13" fill="#ffffff">you are here</text>'
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="1.8s" repeatCount="indefinite"/></g>')
        ly = py + 50
        o.append(f'<text x="{x}" y="{ly}" text-anchor="middle" {b.MONO} font-size="14" fill="{c}">{b.esc(s["when"].upper())}</text>'
                 f'<text x="{x}" y="{ly + 30}" text-anchor="middle" class="sg" font-size="{b.fit(s["title"], 21, 230, .55)}" fill="#ffffff">{b.esc(s["title"])}</text>'
                 f'<text x="{x}" y="{ly + 56}" text-anchor="middle" class="in" font-size="15" fill="#9aa0c4">{b.esc(s.get("place", ""))}</text>')
    o.append(f'<g><g transform="scale(1.9)">{runner.boy(.42)}</g>'
             f'<animateTransform attributeName="transform" type="translate" values="{move}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/></g>')
    label = "My trajectory: " + "; then ".join(f'{s["when"]}, {s["title"]} {s.get("place", "")}'.strip() for s in steps) + ". A boy runs from my undergrad to my MSc and on toward my first AI role."
    return b.panel(W, H, "", "".join(o), label, A), label


def main():
    b = load_build(pathlib.Path(sys.argv[1]))
    cfg, out = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    p = json.loads(cfg.read_text())
    A = p.get("accent", "#d7ff3c")
    b.LINK_COLORS["guides"] = RED
    b.LINK_COLORS["github"] = YELLOW

    (out / "assets/hero.svg").write_text(hero(b, p, A))
    about_svg, _ = about(b, p, A)
    (out / "assets/about.svg").write_text(about_svg)
    for i, l in enumerate(p.get("links", [])[:4]):
        (out / f"assets/link-{i + 1}.svg").write_text(b.link_button(l, A))
    accents = [YELLOW, RED, b.CYAN, b.VIOLET]
    for i, pr in enumerate(p.get("projects", [])[:4]):
        (out / f"assets/project-{i + 1}.svg").write_text(b.card(pr, accents[i % 4]))

    md = (out / "README.md").read_text()
    blocks = md.strip().split("\n\n")
    blocks = [x for x in blocks if "me/" not in x and "assets/tools.svg" not in x and "assets/trajectory.svg" not in x]
    if (out / "me/photo.jpg").exists():
        svg, label = me_panel(b, p, out / "me/photo.jpg", A)
        (out / "me/card.svg").write_text(svg)
        blocks.insert(2, f'<p align="center">\n  <img src="me/card.svg" width="100%" alt="{b.esc(label)}">\n</p>')
    if p.get("trajectory"):
        svg, label = trajectory_panel(b, p["trajectory"], A)
        (out / "assets/trajectory.svg").write_text(svg)
        at = next((i for i, x in enumerate(blocks) if "me/card.svg" in x), 1) + 1
        blocks.insert(at, f'<p align="center">\n  <img src="assets/trajectory.svg" width="100%" alt="{b.esc(label)}">\n</p>')
    if p.get("tool_groups"):
        svg, label = tools_panel(b, p["tool_groups"], A)
        (out / "assets/tools.svg").write_text(svg)
        at = next((i for i, x in enumerate(blocks) if "profile/city-3d.svg" in x), len(blocks))
        blocks.insert(at, f'<p align="center">\n  <img src="assets/tools.svg" width="100%" alt="{b.esc(label)}">\n</p>')
    (out / "README.md").write_text("\n\n".join(blocks) + "\n")
    print("extras done")


if __name__ == "__main__":
    main()
