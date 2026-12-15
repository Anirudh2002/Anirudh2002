"""Draw data/contributions.json as an animated 53 x 7 heatmap SVG.

The boxes slide in diagonally once when the page loads, then stay put.
"""

import json
import os
from datetime import date

ROOT = os.path.join(os.path.dirname(__file__), "..")
PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0"]
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
W, H = 860, 210
BOX, GAP = 13, 3
X0, Y0 = 46, 40


def level(day):
    # GitHub gives levels 0 to 4. I bump very busy days to 5 for the neon top end.
    if day["count"] >= 15:
        return 5
    return min(day["level"], 4)


def main():
    with open(os.path.join(ROOT, "data", "contributions.json")) as f:
        data = json.load(f)
    days = data["days"][-371:]

    # line days up into week columns, Sunday on top like GitHub
    first = date.fromisoformat(days[0]["date"])
    pad = (first.weekday() + 1) % 7
    cells = [None] * pad + days
    weeks = [cells[i:i + 7] for i in range(0, len(cells), 7)][-53:]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<style>.b{opacity:0;animation:drop .45s ease-out forwards}"
        "@keyframes drop{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}</style>",
        f'<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>',
        f'<g font-family="{MONO}">',
    ]

    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text x="12" y="{Y0 + row * (BOX + GAP) + 10}" fill="#8b949e" font-size="10">{label}</text>')

    last_month = None
    for w, week in enumerate(weeks):
        x = X0 + w * (BOX + GAP)
        for d, day in enumerate(week):
            if day is None:
                continue
            month = day["date"][5:7]
            if d == 0 and month != last_month and w < 51:
                name = date.fromisoformat(day["date"]).strftime("%b")
                out.append(f'<text x="{x}" y="{Y0 - 10}" fill="#8b949e" font-size="11">{name}</text>')
                last_month = month
            tip = f'{day["count"]} on {day["date"]}'
            out.append(
                f'<rect class="b" style="animation-delay:{(w + d) * 0.018:.2f}s" x="{x}" y="{Y0 + d * (BOX + GAP)}" '
                f'width="{BOX}" height="{BOX}" rx="3" fill="{PALETTE[level(day)]}"><title>{tip}</title></rect>'
            )

    y = H - 26
    out.append(
        f'<text x="{X0}" y="{y}" fill="#c9d1d9" font-size="13">'
        f'<tspan fill="#39d353" font-weight="700">{data["total"]:,}</tspan> contributions in the last year'
        f'<tspan fill="#8b949e">  ·  streak </tspan><tspan fill="#d29922">{data["current_streak"]}d</tspan>'
        f'<tspan fill="#8b949e">  ·  best </tspan><tspan fill="#bc8cff">{data["longest_streak"]}d</tspan></text>'
    )
    lx = W - 180
    out.append(f'<text x="{lx}" y="{y}" fill="#8b949e" font-size="11">Less</text>')
    for i, col in enumerate(PALETTE):
        out.append(f'<rect x="{lx + 34 + i * 17}" y="{y - 11}" width="13" height="13" rx="3" fill="{col}"/>')
    out.append(f'<text x="{lx + 34 + 6 * 17 + 4}" y="{y}" fill="#8b949e" font-size="11">More</text>')
    out.append("</g></svg>")

    with open(os.path.join(ROOT, "contrib-heatmap.svg"), "w") as f:
        f.write("".join(out))
    print("wrote contrib-heatmap.svg")


if __name__ == "__main__":
    main()
