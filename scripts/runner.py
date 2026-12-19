"""Draws profile/runner.svg: a little boy running across my contribution graph, chasing a
streak flame he never quite catches. Every day with contributions lights up as he runs past it.
Real data from the GitHub GraphQL API (same fetch as city.py). Standard library only.

Usage: GITHUB_TOKEN=... python3 scripts/runner.py <github-user> <output.svg> [--accent "#d7ff3c"]
"""
import datetime as dt
import os
import sys

from city import fetch, level

P, S = 15, 12            # cell pitch, cell size
GX, GY = 34, 78          # grid origin inside the panel
LW = 30                  # room on the left for the Mon / Wed / Fri labels
SPEED = 70.0             # px per second, a steady jog
ACCENT = "#d7ff3c"       # set with --accent
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
SKIN, HAIR, SHORTS, SHOE = "#f2c39b", "#2b1d16", "#2c3e8f", "#ffffff"


def palette(accent):
    a = [int(accent[i:i + 2], 16) for i in (1, 3, 5)]
    base = (11, 18, 48)
    return ["#ffffff"] + ["#" + "".join(f"{round(b + (x - b) * t):02x}" for x, b in zip(a, base)) for t in (.72, .82, .91)] + [accent]


def streaks(weeks):
    days = [d for w in weeks for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            cur += 1
        elif i == 0:
            continue  # today isn't over yet
        else:
            break
    return cur, best


def boy(stride):
    """Side view, facing right, hip at (0,0). Legs and arms swing in opposite pairs."""
    def limb(x2, y2, colour, width, swing, phase, pivot=(0, 0), foot=None):
        a, b = (swing, -swing) if phase == 0 else (-swing, swing)
        px, py = pivot
        end = f'<circle cx="{x2}" cy="{y2}" r="3.2" fill="{foot}"/>' if foot else ""
        return (f'<g><line x1="{px}" y1="{py}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>{end}'
                f'<animateTransform attributeName="transform" type="rotate" values="{a} {px} {py};{b} {px} {py};{a} {px} {py}" dur="{stride}s" repeatCount="indefinite"/></g>')

    back_leg = limb(0, 17, "#1f2f73", 5, 38, 1, foot=SHOE)
    back_arm = limb(0, -3, SKIN, 3.6, 45, 0, pivot=(0, -15))
    front_leg = limb(0, 17, SHORTS, 5.4, 38, 0, foot=SHOE)
    front_arm = limb(0, -3, SKIN, 3.8, 45, 1, pivot=(0, -15))
    torso = f'<rect x="-5" y="-19" width="11" height="20" rx="5" fill="{ACCENT}" transform="rotate(10)"/>'
    head = (f'<circle cx="3.5" cy="-26" r="7" fill="{SKIN}"/>'
            f'<path d="M-3.5 -27 Q-2 -35 5 -34 Q11 -33 10.5 -27 Q6 -30 1 -29 Z" fill="{HAIR}"/>'
            f'<circle cx="7" cy="-26" r="1.1" fill="#1b1b1b"/>'
            f'<path d="M6 -22.5 Q8 -21.5 9.5 -23" stroke="#8a4b2f" stroke-width="1" fill="none" stroke-linecap="round"/>')
    bounce = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="{stride / 2}s" repeatCount="indefinite"/>'
    return f'<g>{back_leg}{back_arm}{torso}{front_leg}{front_arm}{head}{bounce}</g>'


def flame(cur, best):
    label = f"{cur}d streak" if cur else f"best {best}d"
    flicker = '<animateTransform attributeName="transform" type="scale" values="1 1;.92 1.08;1.05 .95;1 1" dur=".6s" repeatCount="indefinite"/>'
    return (f'<g><g>{flicker}'
            f'<path d="M0 -26 C9 -16 11 -9 8 -2 C6 3 -6 3 -8 -2 C-11 -9 -6 -14 -3 -20 C-2 -14 0 -12 2 -11 C3 -16 2 -21 0 -26 Z" fill="#ff7a2f"/>'
            f'<path d="M0 -15 C5 -10 5 -5 3 -1 C1 2 -3 2 -4 -1 C-6 -5 -3 -8 0 -15 Z" fill="#ffd23f"/></g>'
            f'<rect x="-40" y="-50" width="80" height="18" rx="9" fill="#ffffff" fill-opacity=".1" stroke="#ff9a4d" stroke-opacity=".6"/>'
            f'<text x="0" y="-37" {MONO} font-size="11" font-weight="700" fill="#ffb36b" text-anchor="middle">{label}</text></g>')


BADGE = 150  # room on the right for the streak circle


def badge(cx, cy, cur, best):
    """Big fixed circle with the streak count, sitting beside the grid."""
    count = cur if cur else best
    word = "day streak" if cur else "best streak"
    size = 40 if count < 100 else 32
    return (f'<g transform="translate({cx} {cy})">'
            f'<circle r="58" fill="url(#glow)"/>'
            f'<circle r="46" fill="#ff9a4d" fill-opacity=".1" stroke="#ff9a4d" stroke-opacity=".8" stroke-width="3">'
            f'<animate attributeName="stroke-opacity" values=".8;.4;.8" dur="2s" repeatCount="indefinite"/></circle>'
            f'<circle r="55" fill="none" stroke="#ffd23f" stroke-opacity=".75" stroke-width="2" stroke-dasharray="8 12">'
            f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="8s" repeatCount="indefinite"/></circle>'
            f'<g transform="translate(0 -55)"><g transform="scale(.75)">'
            f'<path d="M0 -26 C9 -16 11 -9 8 -2 C6 3 -6 3 -8 -2 C-11 -9 -6 -14 -3 -20 C-2 -14 0 -12 2 -11 C3 -16 2 -21 0 -26 Z" fill="#ff7a2f"/>'
            f'<path d="M0 -15 C5 -10 5 -5 3 -1 C1 2 -3 2 -4 -1 C-6 -5 -3 -8 0 -15 Z" fill="#ffd23f"/>'
            f'<animateTransform attributeName="transform" type="scale" values=".75 .75;.69 .81;.79 .71;.75 .75" dur=".6s" repeatCount="indefinite"/></g></g>'
            f'<text y="{size * .36:.0f}" {MONO} font-size="{size}" font-weight="800" fill="#ffffff" text-anchor="middle">{count}</text>'
            f'<text y="76" {MONO} font-size="12" font-weight="700" fill="#ffb36b" text-anchor="middle">{word}</text></g>')


def render(weeks, total):
    cells = palette(ACCENT)
    n = len(weeks)
    grid_w = n * P - (P - S)
    W = GX * 2 + LW + grid_w + BADGE
    grid_bottom = GY + 7 * P - (P - S)
    lane = grid_bottom + 52
    H = lane + 54
    cur, best = streaks(weeks)

    days = {}
    for c, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            days[(c, d["weekday"])] = d["contributionCount"]
    active = sum(1 for v in days.values() if v)

    start, end = -40.0, W + 90.0
    run_t = (end - start) / SPEED
    T = run_t + 1.2
    stride = .42

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="A little boy runs across the contribution graph chasing a streak flame. Days with contributions light up as he passes.">',
         '<defs><linearGradient id="sky" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#161c4e"/><stop offset=".6" stop-color="#0b1030"/><stop offset="1" stop-color="#060a16"/></linearGradient>'
         f'<radialGradient id="glow"><stop offset="0" stop-color="#ff9a4d" stop-opacity=".55"/><stop offset="1" stop-color="#ff9a4d" stop-opacity="0"/></radialGradient>'
         f'<filter id="cellglow" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="3"/></filter><clipPath id="panel"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         f'<g clip-path="url(#panel)"><rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # drifting background dots, like the other panels
    for i in range(26):
        x, y = (i * 137 + 21) % W, (i * 53 + 9) % (H - 30)
        o.append(f'<circle cx="{x}" cy="{y}" r="{.8 + i % 3 * .4:.1f}" fill="#ffffff" opacity=".25">'
                 f'<animate attributeName="opacity" values=".08;.45;.08" dur="{3 + i % 5}s" begin="{i % 6 * .5}s" repeatCount="indefinite"/></circle>')

    # contribution grid; active days flash as the boy runs under their column
    for (c, r), cnt in days.items():
        x, y = GX + LW + c * P, GY + r * P
        if not cnt:
            o.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="2.5" fill="#ffffff" fill-opacity=".05"/>')
            continue
        k = min(max((x + S / 2 - start) / SPEED / T, 0.001), .98)
        lv = level(cnt)
        # the day stays dim until the boy runs past, then it glows and stays lit
        o.append(f'<g opacity=".3"><animate attributeName="opacity" values=".3;.3;1;1" keyTimes="0;{k:.4f};{min(k + .008, .99):.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>'
                 f'<rect x="{x - 3}" y="{y - 3}" width="{S + 6}" height="{S + 6}" rx="5" fill="{ACCENT}" opacity=".55" filter="url(#cellglow)"/>'
                 f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="2.5" fill="{cells[lv]}"/></g>')
        o.append(f'<rect x="{x - 2}" y="{y - 2}" width="{S + 4}" height="{S + 4}" rx="4" fill="none" stroke="#ffffff" stroke-width="1.6" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k:.4f};{min(k + .01, .99):.4f};{min(k + .06, .995):.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/></rect>')

    # today's cell: a pulsing ring, so the newest day always stands out
    last_c = len(weeks) - 1
    last_day = weeks[-1]["contributionDays"][-1]
    tx, ty = GX + LW + last_c * P, GY + last_day["weekday"] * P
    ring = ACCENT if last_day["contributionCount"] else "#8f9bc4"
    o.append(f'<rect x="{tx - 3}" y="{ty - 3}" width="{S + 6}" height="{S + 6}" rx="5" fill="none" stroke="{ring}" stroke-width="1.6">'
             f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></rect>')
    o.append(f'<text x="{tx + S / 2}" y="{GY - 22}" {MONO} font-size="10" fill="{ring}" text-anchor="middle">today</text>')

    # GitHub-style labels: month names over the first week of each month, Mon / Wed / Fri on the left
    prev_month, last_x = None, -99
    for c, wk in enumerate(weeks):
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if wk["contributionDays"][0]["weekday"] != 0 and c != 0:
            continue
        if first.month != prev_month:
            x = GX + LW + c * P
            if x - last_x >= 3 * P and not (c == 0 and first.day > 14):
                o.append(f'<text x="{x}" y="{GY - 8}" {MONO} font-size="10" fill="#8f9bc4">{first:%b}</text>')
                last_x = x
            prev_month = first.month
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(f'<text x="{GX}" y="{GY + r * P + S - 2}" {MONO} font-size="10" fill="#8f9bc4">{name}</text>')

    # running track
    o.append(f'<line x1="{GX}" y1="{lane + 19}" x2="{W - GX}" y2="{lane + 19}" stroke="#ffffff" stroke-opacity=".18" stroke-width="2" stroke-dasharray="10 8">'
             f'<animate attributeName="stroke-dashoffset" values="0;-36" dur="1s" repeatCount="indefinite"/></line>')

    move = f'values="{start} {lane};{end} {lane};{end} {lane}" keyTimes="0;{run_t / T:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"'
    lead = 86
    # flame a little ahead, always just out of reach
    o.append(f'<g><circle r="30" cy="-10" fill="url(#glow)"/>{flame(cur, best)}'
             f'<animateTransform attributeName="transform" type="translate" values="{start + lead} {lane + 6};{end + lead} {lane + 6};{end + lead} {lane + 6}" '
             f'keyTimes="0;{run_t / T:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/></g>')
    # dust puffs kicked up behind him
    for i in range(3):
        o.append(f'<g><circle cx="{-12 - i * 7}" cy="17" r="{2.6 - i * .6:.1f}" fill="#ffffff" opacity=".0">'
                 f'<animate attributeName="opacity" values="0;.35;0" dur="{stride}s" begin="{i * .14:.2f}s" repeatCount="indefinite"/></circle>'
                 f'<animateTransform attributeName="transform" type="translate" {move}/></g>')
    o.append(f'<g><g transform="scale(1.3)">{boy(stride)}</g><animateTransform attributeName="transform" type="translate" {move}/></g>')

    o.append(badge(GX + LW + grid_w + BADGE / 2 + 4, GY + 3.5 * P + 4, cur, best))
    o.append(f'<text x="{GX}" y="36" {MONO} font-size="14" font-weight="600" fill="{ACCENT}">~/streak-chaser</text>')
    o.append(f'<text x="{W - GX}" y="36" {MONO} font-size="12" fill="#8f9bc4" text-anchor="end">he lights up every day I ship. the streak keeps running.</text>')
    o.append(f'<text x="{GX}" y="{H - 16}" {MONO} font-size="12" fill="#8f9bc4">{active} active days · {total:,} contributions · streak {cur}d · best {best}d</text>')
    o.append(f'<text x="{W - GX}" y="{H - 16}" {MONO} font-size="12" fill="#5d6890" text-anchor="end">updated {dt.date.today():%d %b %Y}</text>')
    o.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>')
    return "".join(o)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--accent" in args:
        i = args.index("--accent")
        ACCENT = args[i + 1]
        del args[i:i + 2]
    login, out = args[0], args[1]
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN")
    data = fetch(login, token)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render(data["weeks"], data["total"]))
    print(f"wrote {out}")
