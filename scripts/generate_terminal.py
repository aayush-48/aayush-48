"""Generate assets/terminal.svg: a neofetch-style terminal card.

The ASCII workstation art on the left types itself out line by line and the
profile info on the right prints alongside it. GitHub strips JavaScript from
READMEs, so the animation uses SMIL <animate> clip-path wipes, which GitHub
renders in images.

Run:  python scripts/generate_terminal.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"

# ---------------------------------------------------------------- content --

SCREEN_W = 27  # inner width of the laptop screen
ART_W = 39     # width the laptop is centred in


def _laptop() -> list[str]:
    sw = SCREEN_W
    rows = [
        "." + "-" * (sw + 4) + ".",
        "| ." + "-" * sw + ". |",
    ]
    for text in [
        "$ whoami",
        "Aayush Shah",
        "AI Engineer & Developer",
        "Mumbai, India",
        "$ cat focus.txt",
        "Agentic AI | ML | Backend",
        "$ _",
    ]:
        rows.append("| |" + (" " + text).ljust(sw) + "| |")
    rows += [
        "| '" + "-" * sw + "' |",
        "'" + "-" * (sw + 4) + "'",
        "/  " + "_" * 25 + "  \\",
        "/  [" + "_|" * 12 + "_]  \\",
        "/  [__|" + "_|" * 11 + "__]  \\",
        "/   [___|_|" + "_" * 15 + "|_|___]   \\",
        "'" + "-" * 37 + "'",
    ]
    return [r.center(ART_W).rstrip() for r in rows]


def _art() -> list[str]:
    laptop = _laptop()
    side = {  # pizza slice sitting to the right of the laptop
        3: "  .---------.",
        4: "  (_________)",
        5: "   \ o  . o/",
        6: "    \ .  o/",
        7: "     \ o /",
        8: "      \./",
        9: "       V",
    }
    return [row.ljust(ART_W) + side.get(i, "") if i in side else row
            for i, row in enumerate(laptop)]


ART = _art()

INFO = [
    ("title", "aayush@dev"),
    ("rule", "-" * 48),
    ("kv", "Role", "AI Engineer / Software Developer"),
    ("kv", "Exp", "Former Tech Developer Intern @ Barclays"),
    ("kv", "Study", "Computer Engineering @ SPIT Mumbai"),
    ("kv", "Focus", "AI/ML, Agentic Systems, Backend Engg."),
    ("kv", "Research", "Co-author, IEEE AI-SIIS 2026"),
    ("kv", "Langs", "C, C++, Python, Java, JavaScript, SQL"),
    ("kv", "Web", "React, Node, Express, FastAPI"),
    ("kv", "Data", "PostgreSQL, MongoDB, Neo4j"),
    ("kv", "AI/ML", "LangChain, LangGraph, Google ADK, MCP"),
    ("kv", "Cloud", "AWS, GCP, Docker, Vercel, Render"),
    ("kv", "Location", "Mumbai, India"),
    ("blank",),
    ("swatch",),
]

# ----------------------------------------------------------------- layout --

W, H = 1040, 510
FONT = 15
CW = FONT * 0.61          # approx monospace advance width
LH = 22                   # line height
TOP = 104                 # baseline of first content line
ART_X, INFO_X = 30, 525
PROMPT = "aayush@dev:~$ neofetch --profile aayush-48"

BG, BAR = "#0d1117", "#161b22"
PURPLE, VIOLET, CYAN = "#c4a1ff", "#a78bfa", "#7ee0ff"
TEXT, MUTED, GREEN = "#c9d1d9", "#6e7681", "#7ee787"
SWATCHES = ["#ff7b72", "#ffa657", "#f2cc60", "#7ee787", "#7ee0ff",
            "#79c0ff", "#a78bfa", "#c4a1ff"]

# ----------------------------------------------------------------- timing --

PROMPT_START, PROMPT_DUR = 0.4, 1.6
ART_START, ART_STEP = 2.2, 0.16
INFO_START, INFO_STEP = 2.5, 0.2


def typed(idx: int, x: float, y: float, chars: int, begin: float,
          dur: float, body: str) -> tuple[str, str]:
    """Return (clipPath def, text element) for one line that wipes in."""
    w = chars * CW + 6
    clip = (
        f'<clipPath id="c{idx}"><rect x="{x - 2:.1f}" y="{y - FONT - 2}" '
        f'width="0" height="{LH + 2}">'
        f'<animate attributeName="width" from="0" to="{w:.1f}" '
        f'begin="{begin:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
        f"</rect></clipPath>"
    )
    text = f'<g clip-path="url(#c{idx})">{body}</g>'
    return clip, text


def build() -> str:
    defs, body = [], []
    n = 0

    # prompt line
    y = 66
    clip, el = typed(
        n, ART_X, y, len(PROMPT), PROMPT_START, PROMPT_DUR,
        f'<text x="{ART_X}" y="{y}" class="t">'
        f'<tspan fill="{GREEN}">aayush@dev</tspan>'
        f'<tspan fill="{MUTED}">:</tspan><tspan fill="{CYAN}">~</tspan>'
        f'<tspan fill="{MUTED}">$ </tspan>'
        f'<tspan fill="{TEXT}">neofetch --profile aayush-48</tspan></text>',
    )
    defs.append(clip); body.append(el); n += 1

    # ascii art
    for i, line in enumerate(ART):
        y = TOP + i * LH
        clip, el = typed(
            n, ART_X, y, len(line), ART_START + i * ART_STEP, 0.35,
            f'<text x="{ART_X}" y="{y}" class="t art">{escape(line)}</text>',
        )
        defs.append(clip); body.append(el); n += 1

    # info column
    for j, item in enumerate(INFO):
        y = TOP + j * LH
        begin = INFO_START + j * INFO_STEP
        kind = item[0]
        if kind == "blank":
            continue
        if kind == "title":
            inner = (f'<text x="{INFO_X}" y="{y}" class="t b">'
                     f'<tspan fill="{GREEN}">aayush</tspan>'
                     f'<tspan fill="{TEXT}">@</tspan>'
                     f'<tspan fill="{CYAN}">dev</tspan></text>')
            chars = len(item[1])
        elif kind == "rule":
            inner = (f'<text x="{INFO_X}" y="{y}" class="t" '
                     f'fill="{MUTED}">{item[1]}</text>')
            chars = len(item[1])
        elif kind == "kv":
            key, val = item[1], item[2]
            pad = key.ljust(10)
            inner = (f'<text x="{INFO_X}" y="{y}" class="t" '
                     f'xml:space="preserve">'
                     f'<tspan fill="{PURPLE}" class="b">{escape(pad)}</tspan>'
                     f'<tspan fill="{TEXT}">{escape(val)}</tspan></text>')
            chars = len(pad) + len(val)
        else:  # swatch row
            size = 22
            inner = "".join(
                f'<rect x="{INFO_X + k * (size + 4)}" y="{y - 16}" '
                f'width="{size}" height="{size - 6}" rx="3" fill="{c}"/>'
                for k, c in enumerate(SWATCHES)
            )
            chars = len(SWATCHES) * 3
        clip, el = typed(n, INFO_X, y, chars, begin, 0.5, inner)
        defs.append(clip); body.append(el); n += 1

    # blinking cursor after everything has printed
    last_art = ART_START + len(ART) * ART_STEP + 0.4
    last_info = INFO_START + len(INFO) * INFO_STEP + 0.5
    cursor_y = TOP + len(ART) * LH + 8
    done = max(last_art, last_info)
    cursor = (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" begin="{done:.2f}s" '
        f'dur="0.01s" fill="freeze"/>'
        f'<text x="{ART_X}" y="{cursor_y}" class="t">'
        f'<tspan fill="{GREEN}">aayush@dev</tspan>'
        f'<tspan fill="{MUTED}">:</tspan><tspan fill="{CYAN}">~</tspan>'
        f'<tspan fill="{MUTED}">$ </tspan></text>'
        f'<rect x="{ART_X + 14 * CW:.1f}" y="{cursor_y - FONT + 2}" '
        f'width="{CW:.1f}" height="{FONT + 1}" fill="{PURPLE}">'
        f'<animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>'
        f"</g>"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal running neofetch for Aayush: AI engineer and software developer from Mumbai">
<style>
.t {{ font-family: 'JetBrains Mono','Fira Code',Consolas,'SFMono-Regular',Menlo,'DejaVu Sans Mono',monospace; font-size:{FONT}px; white-space:pre; }}
.b {{ font-weight:700; }}
.art {{ fill:url(#g); }}
</style>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{PURPLE}"/><stop offset="0.55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
</linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{VIOLET}" stop-opacity="0.7"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0.35"/>
</linearGradient>
{''.join(defs)}
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="url(#edge)" stroke-width="1.5"/>
<path d="M1 15 a14 14 0 0 1 14 -14 h{W - 30} a14 14 0 0 1 14 14 v21 h-{W - 2} z" fill="{BAR}"/>
<circle cx="26" cy="19" r="6" fill="#ff5f57"/><circle cx="46" cy="19" r="6" fill="#febc2e"/><circle cx="66" cy="19" r="6" fill="#28c840"/>
<text x="{W / 2}" y="24" text-anchor="middle" class="t" fill="{MUTED}" font-size="13">aayush@dev: ~ — zsh</text>
{''.join(body)}
{cursor}
</svg>
"""


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print("\n".join(ART))
    print(f"wrote {OUT}")
