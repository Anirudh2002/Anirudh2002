"""Neofetch style info card. Edit LINES when something changes, then rerun.

STATIC=1 python scripts/make_info_card.py  gives a frozen frame for previews.
"""

import os
from xml.sax.saxutils import escape

ROOT = os.path.join(os.path.dirname(__file__), "..")
STATIC = os.environ.get("STATIC") == "1"
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"

LINES = [
    ("OS", "MSc @ University of Liverpool"),
    ("Host", "United Kingdom"),
    ("Role", "AI / ML engineer in the making"),
    ("Now", "BioBERT for virus host NER + RE"),
    ("Prev", "CNN plant disease detection"),
    ("Stack", "Python, PyTorch, TensorFlow"),
    ("", "Transformers, spaCy, scikit-learn"),
    ("Data", "Pandas, NumPy, Apache Spark"),
    ("HPC", "OpenMP, MPI on Barkla"),
    ("Learning", "LLMs, RAG, agents, MLOps"),
    ("Side quest", "a personal AI assistant"),
    ("Uptime", "powered by chai"),
    ("Contact", "anirudhbharadwaj2002@gmail.com"),
]
COLOURS = ["#0d1117", "#ff7b72", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#c9d1d9"]


def main():
    w, h = 490, 560
    anim = "" if STATIC else (
        ".l{opacity:0;animation:slidein .5s ease forwards}"
        "@keyframes slidein{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}"
        ".cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}}"
    )
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f"<style>{anim}</style>",
        f'<rect width="{w}" height="{h}" rx="10" fill="#0d1117" stroke="#30363d"/>',
        '<circle cx="20" cy="18" r="6" fill="#ff5f56"/><circle cx="40" cy="18" r="6" fill="#ffbd2e"/>'
        '<circle cx="60" cy="18" r="6" fill="#27c93f"/>',
        f'<g font-family="{MONO}" font-size="15">',
    ]

    def line(i, body):
        delay = 1.0 + i * 0.12
        out.append(f'<g class="l" style="animation-delay:{delay:.2f}s">{body}</g>')

    y = 66
    line(0, f'<text x="24" y="{y}" fill="#58a6ff" font-weight="700">anirudh<tspan fill="#c9d1d9">@</tspan>github</text>')
    y += 28
    line(1, f'<text x="24" y="{y}" fill="#8b949e">{"-" * 26}</text>')
    for i, (k, v) in enumerate(LINES, start=2):
        y += 30
        key = f"{escape(k)}:" if k else ""
        line(i, f'<text x="24" y="{y}" xml:space="preserve"><tspan fill="#ff7b72" font-weight="700">{key}</tspan>'
                f'<tspan x="132" fill="#c9d1d9">{escape(v)}</tspan></text>')
    y += 34
    swatches = "".join(f'<rect x="{24 + j * 28}" y="{y - 14}" width="26" height="20" fill="{c}"/>' for j, c in enumerate(COLOURS))
    line(len(LINES) + 2, swatches)
    y += 40
    line(len(LINES) + 3, f'<text x="24" y="{y}" fill="#3fb950">➜ <tspan fill="#58a6ff">~</tspan></text>'
                         f'<rect class="cur" x="58" y="{y - 14}" width="9" height="18" fill="#c9d1d9"/>')
    out.append("</g></svg>")

    with open(os.path.join(ROOT, "info-card.svg"), "w") as f:
        f.write("".join(out))
    print("wrote info-card.svg")


if __name__ == "__main__":
    main()
