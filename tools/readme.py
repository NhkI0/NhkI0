"""Builds the live profile README (README.md + assets/) at the repo root.

Run:  python tools/readme.py
Edit PROJECTS / STACK below and re-run. Stats cards are made separately by tools/stats.py.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import random

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent

PROJECTS = [
    {"slug": "archipelago", "repo": "archipelago-web-dashboard", "short": "ARCHIPELAGO",
     "desc": "Self-hosted player dashboard and hint manager for Archipelago multiworld games, with live tracking and a death leaderboard.",
     "tags": ["Python", "TypeScript"]},
    {"slug": "watersim", "repo": "simulateur-multi-procede", "short": "WATER SIM",
     "desc": "Modular wastewater-treatment simulator: models COD, nitrogen and phosphorus removal, energy use and full treatment chains.",
     "tags": ["Python", "TensorFlow"]},
    {"slug": "livechat", "repo": "discord-livechat", "short": "LIVECHAT",
     "desc": "Click-through desktop overlay that shows Discord media on screen, built on WebSockets.",
     "tags": ["TypeScript", "Node.js"]},
    {"slug": "spotifydock", "repo": "SpotifyDock", "short": "SPOTIFYDOCK",
     "desc": "Spotify mini-player that docks to the Windows taskbar.",
     "tags": ["C#", ".NET 8"]},
]

MONO = "'JetBrains Mono', 'SF Mono', Consolas, Menlo, 'DejaVu Sans Mono', monospace"
SANS = "'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', sans-serif"


def e(s):
    return escape(s)


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


# Every card and bar gets PAD units of transparent margin left and right. Full-width images (800 wide)
# and half-width cards (395 wide) then share one scale: 810 = 2 x 405. Shown at 100% / 50% with no
# whitespace between a pair, all edges line up at any width, with a 2*PAD gap between paired cards.
PAD = 5


def svg(w, h, label, body, extra_defs="", pad=PAD):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2*pad}" height="{h}" viewBox="{-pad} 0 {w + 2*pad} {h}" '
            f'role="img" aria-label="{e(label)}"><title>{e(label)}</title>'
            f'<defs>{extra_defs}</defs>{body}</svg>\n')


def write(name, content):
    p = REPO / "assets" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


# Generic glyphs (24x24) for tools with no usable logo.
GLYPHS = {
    "@doc": "M5 2h10l5 5v15H5z M15 2v5h5 M8 11h9M8 14.5h9M8 18h6",                      # Office: a document
}


# (group title, [labels]) -- each group becomes one row of icon tiles (artwork: ICON_SRC below).
STACK = [
    ("Languages", ["Python", "Java", "C", "C++", "C#", "TypeScript", "MATLAB"]),
    ("Frameworks & libraries", ["PyTorch", "TensorFlow", "scikit-learn", "Hugging Face", "OpenCV", "Pandas",
                                "NumPy", "Spring", "Node.js"]),
    ("Apps & tools", ["Jupyter", "MLflow", "JetBrains", "Office", "Ubuntu", "GitHub Actions", "Arduino"]),
]


# ---- all-icons stack: square tiles composed into one SVG per row (works offline from tools/icons) ----
ICONS = TOOLS / "icons"
TILE_BG = "#242938"   # skillicons dark tile colour
# label -> ("skill", id) from skillicons.dev | ("si", slug, colour) from simpleicons.org | ("glyph", key, colour)
ICON_SRC = {
    "Python": ("skill", "py"), "Java": ("skill", "java"), "C": ("skill", "c"), "C++": ("skill", "cpp"),
    "C#": ("skill", "cs"), "TypeScript": ("skill", "ts"), "MATLAB": ("skill", "matlab"),
    "PyTorch": ("skill", "pytorch"), "TensorFlow": ("skill", "tensorflow"), "scikit-learn": ("skill", "sklearn"),
    "Hugging Face": ("si", "huggingface", "#FFD21E"), "OpenCV": ("skill", "opencv"),
    "Pandas": ("si", "pandas", "#ffffff"), "NumPy": ("si", "numpy", "#4dabcf"),
    "Spring": ("skill", "spring"), "Node.js": ("skill", "nodejs"),
    "Jupyter": ("si", "jupyter", "#F37626"), "MLflow": ("si", "mlflow", "#0194E2"),
    "JetBrains": ("si", "jetbrains", "#ffffff"), "Office": ("glyph", "@doc", "#ea6a3a"),
    "Ubuntu": ("skill", "ubuntu"), "GitHub Actions": ("skill", "githubactions"), "Arduino": ("skill", "arduino"),
}


def _tile(label, idx):
    import re as _re
    kind, key, *col = ICON_SRC[label]
    if kind == "skill":
        raw = (ICONS / f"skill-{key}.svg").read_text(encoding="utf-8")
        inner = raw[raw.index("<svg", raw.index("<g")):raw.rindex("</g>")].strip()
        ids = set(_re.findall(r'id="([^"]+)"', inner))
        for i in ids:  # keep gradient ids unique once several icons share one file
            inner = inner.replace(f'id="{i}"', f'id="t{idx}{i}"').replace(f'url(#{i})', f'url(#t{idx}{i})').replace(f'"#{i}"', f'"#t{idx}{i}"')
        return inner
    if kind == "si":
        raw = (ICONS / f"si-{key}.svg").read_text(encoding="utf-8")
        d = " ".join(_re.findall(r' d="([^"]+)"', raw))
    else:  # generic glyph: drawn as an outline so its inner lines stay visible
        return (f'<svg width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="60" fill="{TILE_BG}"/>'
                f'<g transform="translate(53 53) scale(6.25)"><path d="{GLYPHS[key]}" fill="none" stroke="{col[0]}" '
                f'stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></g></svg>')
    return (f'<svg width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="60" fill="{TILE_BG}"/>'
            f'<g transform="translate(53 53) scale(6.25)"><path d="{d}" fill="{col[0]}" fill-rule="evenodd"/></g></svg>')


def icon_row_svg(labels, per_line=9, captions=False):
    """One SVG holding a row of 48px tiles. captions=True adds a small grey name under each tile."""
    size = 256
    step = 400 if captions else 300          # wider slots so names like "GitHub Actions" fit
    cap_h = 110 if captions else 0           # room for the caption under each tile
    row_h = size + cap_h
    rows = [labels[i:i + per_line] for i in range(0, len(labels), per_line)]
    cols = max(len(r) for r in rows)
    pad = (step - size) / 2 if captions else 0
    W = cols * step - (0 if captions else step - size)
    top = 32                                  # small gap under the group title (32 units = 6px)
    H = top + len(rows) * (row_h + 44) - 44
    out = ""
    n = 0
    for ri, r in enumerate(rows):
        off = (cols - len(r)) * step / 2  # centre a shorter last line
        for ci, lab in enumerate(r):
            x, y = off + ci * step + pad, top + ri * (row_h + 44)
            out += f'<g transform="translate({x} {y})"><title>{e(lab)}</title>{_tile(lab, n)}</g>'
            if captions:
                out += (f'<text x="{x + size/2}" y="{y + size + 78}" text-anchor="middle" fill="#8b949e" '
                        f'font-family="{SANS}" font-size="56" font-weight="600">{e(lab)}</text>')
            n += 1
    w_px, h_px = round(W * 48 / size), round(H * 48 / size)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w_px}" height="{h_px}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-label="{e(", ".join(labels))}"><title>{e(", ".join(labels))}</title>{out}</svg>' + "\n")


def stack_icons_block(captions=True):
    parts = []
    for title, items in STACK:
        labels = items
        slug = title.lower().split()[0]
        write(f"stack-{slug}.svg", icon_row_svg(labels, captions=captions))
        parts.append(f"<sub><b>{e(title.upper())}</b></sub><br/>\n"
                     f'<img src="./assets/stack-{slug}.svg" alt="{e(", ".join(labels))}" />')
    return "\n\n".join(parts)


def stats_block():
    """Stats cards are drawn daily by tools/stats.py (.github/workflows/stats.yml); it decides the layout."""
    import stats
    return stats.readme_block()


def project_grid(prefix):
    rows = []
    for i in range(0, len(PROJECTS), 2):
        pair = PROJECTS[i:i + 2]
        rows.append("".join(  # no whitespace between the pair: the gap is the SVGs' own margin
            f'<a href="https://github.com/NhkI0/{p["repo"]}"><img src="./assets/{prefix}{p["slug"]}.svg" width="50%" alt="{p["repo"]}: {e(p["desc"])}" /></a>'
            for p in pair))
    return "<br/>\n".join(rows)


def typing(color, bg, font, lines, dark_color=None):
    """bg=None -> transparent. dark_color -> <picture> that swaps text colour in GitHub dark mode."""
    q = ";".join(l.replace(" ", "+").replace("/", "%2F").replace("·", "%C2%B7") for l in lines)

    def url(c):
        return (f"https://readme-typing-svg.demolab.com?font={font}&weight=600&size=18&duration=3000&pause=1000"
                f"&color={c}&background={bg or '00000000'}&center=true&vCenter=true&width=560&height=34&lines={q}")
    img = f'<img src="{url(color)}" alt="Typing animation" />'
    if not dark_color:
        return img
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{url(dark_color)}" />'
            f'<source media="(prefers-color-scheme: light)" srcset="{url(color)}" />{img}</picture>')


TYPE_LINES = ["French student", "Applied AI · Data Science",
              "Looking for an AI / Data Science internship in the Netherlands"]

# =====================================================================================
# BOARDING PASS  -  navy & gold
# =====================================================================================
# Paper + ink + ONE brand colour (navy) + ONE accent (gold).
P = dict(
    paper="#fbf8f1", ink="#121a3a", grey="#8a8fa3", rule="#e2ddd0", perf="#cfc8b6",
    brand="#13205a", brand_txt="#ffffff", brand_accent="#f2c14e",
    accent="#b07d10",                    # accent used on paper (darker gold, readable)
    board="#13205a", tile="#1c2c72", flap="#f2c14e", board_txt="#ffffff", board_sub="#aab3d6", board_grey="#7f8bbd",
    pills=[("#f2c14e", "#13205a"), ("#ffffff", "#13205a"), ("#ffffff", "#13205a"), ("#7f8bbd", "#13205a")],
    badge=("13205a", "f2c14e"), typing=("13205A", "F2C14E"))


def archipelago_icon(cx, cy, r, color="#2f6c84", gap="#ffffff"):
    """Vector redraw of the Archipelago logo: six 'islands' around a hollow centre.
    Proportions measured from ap-dashboard.online's favicon; `gap` is the background colour."""
    import math
    out = ""
    # (angle in degrees, distance from centre, circle radius), all relative to r
    for ang, dist, rad in [(-90, .72, .34), (-150, .74, .42), (-30, .74, .42),
                           (155, .69, .45), (25, .69, .45), (90, .66, .46)]:
        a = math.radians(ang)
        out += (f'<circle cx="{cx + math.cos(a)*dist*r:.2f}" cy="{cy + math.sin(a)*dist*r:.2f}" r="{rad*r:.2f}" '
                f'fill="{color}" stroke="{gap}" stroke-width="{r*0.09:.2f}"/>')
    return out


def flap(text, x, y, size, fg, bg):
    w, h, out = size * 0.95, size * 1.45, ""
    for i, ch in enumerate(text):
        cx = x + i * (w + 3)
        out += (f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" rx="2" fill="{bg}"/>'
                f'<path d="M{cx} {y+h/2}H{cx+w}" stroke="#000" stroke-width="1" opacity=".35"/>')
        if ch != " ":
            out += (f'<text x="{cx+w/2}" y="{y+h*0.73}" text-anchor="middle" fill="{fg}" font-family="{MONO}" '
                    f'font-size="{size}" font-weight="bold">{e(ch)}</text>')
    return out


def boarding():
    W, H, STUB = 800, 290, 590
    b = (f'<clipPath id="pass"><path d="M12 0H{STUB-10}a10 10 0 0 0 20 0H{W-12}a12 12 0 0 1 12 12V{H-12}a12 12 0 0 1-12 12'
         f'H{STUB+10}a10 10 0 0 0-20 0H12A12 12 0 0 1 0 {H-12}V12A12 12 0 0 1 12 0Z"/></clipPath>')
    body = f'<g clip-path="url(#pass)"><rect width="{W}" height="{H}" fill="{P["paper"]}"/>'
    body += f'<rect width="{W}" height="54" fill="{P["brand"]}"/>'
    body += (f'<text x="28" y="34" fill="{P["brand_txt"]}" font-family="{SANS}" font-size="20" font-weight="bold" letter-spacing="1">✈ DOPAMINE AIR</text>'
             f'<text x="{STUB-24}" y="33" text-anchor="end" fill="{P["brand_accent"]}" font-family="{SANS}" font-size="11" font-weight="bold" letter-spacing="2.5">BOARDING PASS · ABOUT ME</text>'
             f'<text x="{(STUB+W)/2}" y="33" text-anchor="middle" fill="{P["brand_txt"]}" font-family="{SANS}" font-size="11" font-weight="bold" letter-spacing="2.5">PASSENGER COPY</text>')
    stops = [("OSR", "VŠB Ostrava", "CZ"), ("VNO", "Vilnius Tech", "LT"), ("SCL", "U. B. O'Higgins", "CL · NOW"), ("AMS", "Internship?", "NL · NEXT")]
    xs = [48, 190, 332, 474]
    body += f'<text x="28" y="80" fill="{P["grey"]}" font-family="{SANS}" font-size="10" font-weight="bold" letter-spacing="2">PASSENGER</text>'
    body += f'<text x="28" y="100" fill="{P["ink"]}" font-family="{SANS}" font-size="17" font-weight="bold">DOPAMINE / NHKI0  ·  AI ENGINEER</text>'
    for i in range(3):
        x1, x2 = xs[i] + 62, xs[i + 1] - 14
        dash = "5 5" if i == 2 else "0"
        col = P["accent"] if i == 2 else P["ink"]
        body += f'<path d="M{x1} 140 Q{(x1+x2)/2} 116 {x2} 140" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="{dash}"/>'
    body += (f'<text x="{(xs[2]+52+xs[3])/2}" y="137" text-anchor="middle" fill="{P["accent"]}" font-family="{SANS}" font-size="24">✈'
             f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></text>')
    for i, (code, name, sub) in enumerate(stops):
        x = xs[i]
        body += (f'<text x="{x+24}" y="152" text-anchor="middle" fill="{P["accent"] if i == 3 else P["ink"]}" font-family="{SANS}" font-size="30" font-weight="bold" letter-spacing="-.5">{code}</text>'
                 f'<text x="{x+24}" y="172" text-anchor="middle" fill="{P["ink"]}" font-family="{SANS}" font-size="11">{e(name)}</text>'
                 f'<text x="{x+24}" y="187" text-anchor="middle" fill="{P["accent"] if i >= 2 else P["grey"]}" font-family="{SANS}" font-size="9.5" font-weight="bold" letter-spacing="1.5">{e(sub)}</text>')
    body += f'<path d="M28 204H{STUB-24}" stroke="{P["rule"]}"/>'
    fields = [("CLASS", "APPLIED AI / DATA"), ("SEAT", "ERASMUS 03"), ("GATE", "nguengant.fr"), ("STATUS", "SEEKING INTERN")]
    for i, (k, v) in enumerate(fields):
        x = 28 + i * 138
        body += (f'<text x="{x}" y="226" fill="{P["grey"]}" font-family="{SANS}" font-size="10" font-weight="bold" letter-spacing="2">{k}</text>'
                 f'<text x="{x}" y="248" fill="{P["accent"] if k == "STATUS" else P["ink"]}" font-family="{SANS}" font-size="14" font-weight="bold">{e(v)}</text>')
    body += (f'<text x="28" y="274" fill="{P["grey"]}" font-family="{MONO}" font-size="10" letter-spacing="1">'
             f'APPLIED AI · DATA SCIENCE · SOFTWARE · ENGINEERING — CURIOSITY ON BOARD</text>')
    sx = STUB + 26
    body += (f'<text x="{sx}" y="84" fill="{P["grey"]}" font-family="{SANS}" font-size="10" font-weight="bold" letter-spacing="2">NAME</text>'
             f'<text x="{sx}" y="104" fill="{P["ink"]}" font-family="{SANS}" font-size="16" font-weight="bold">Noé G</text>'
             f'<text x="{sx}" y="134" fill="{P["grey"]}" font-family="{SANS}" font-size="10" font-weight="bold" letter-spacing="2">FLIGHT</text>'
             f'<text x="{sx}" y="160" fill="{P["ink"]}" font-family="{SANS}" font-size="24" font-weight="bold">SCL <tspan fill="{P["accent"]}">→</tspan> AMS</text>')
    rnd = random.Random(7)
    x = sx
    while x < W - 30:
        bw = rnd.choice([1, 1, 2, 3])
        body += f'<rect x="{x}" y="184" width="{bw}" height="56" fill="{P["ink"]}"/>'
        x += bw + rnd.choice([1, 2, 2, 3])
    body += f'<text x="{(sx+W-26)/2}" y="258" text-anchor="middle" fill="{P["grey"]}" font-family="{MONO}" font-size="10" letter-spacing="2">NK0 2026 ERASMUS</text>'
    body += '</g>'
    body += f'<path d="M{STUB} 12V{H-12}" stroke="{P["perf"]}" stroke-width="1.5" stroke-dasharray="4 5"/>'
    write("banner.svg", svg(W, H, "Boarding pass — Dopamine", body, b))

    edge = ""
    for key, text in [("stack", "CARGO · STACK"), ("projects", "DEPARTURES"), ("stats", "FLIGHT LOG")]:
        b = (f'<rect x=".75" y=".75" width="798.5" height="54.5" rx="6" fill="{P["board"]}"{edge}/>'
             + flap(text, 20, 13, 18, P["flap"], P["tile"]) +
             f'<text x="780" y="25" text-anchor="end" fill="{P["board_grey"]}" font-family="{MONO}" font-size="10" letter-spacing="2">TERMINAL NK0</text>'
             f'<text x="780" y="41" text-anchor="end" fill="{P["pills"][0][0]}" font-family="{MONO}" font-size="12" font-weight="bold">● LIVE</text>')
        write(f"h-{key}.svg", svg(800, 56, text, b))

    statuses = ["BOARDING", "ON TIME", "ON TIME", "LANDED"]
    for i, p in enumerate(PROJECTS):
        w, h = 395, 200
        st = statuses[i]
        pbg, pfg = P["pills"][i]
        b = (f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="8" fill="{P["board"]}"{edge}/>'
             f'<text x="18" y="28" fill="{P["board_grey"]}" font-family="{MONO}" font-size="10" letter-spacing="2">FLIGHT NK-{i+1:02d}</text>'
             f'<text x="{w-18}" y="28" text-anchor="end" fill="{P["board_grey"]}" font-family="{MONO}" font-size="10" letter-spacing="2">GATE {e(p["tags"][0].upper())}</text>'
             + flap(p["short"], 18, 40, 16, P["flap"], P["tile"]) +
             f'<text x="18" y="96" fill="{P["board_txt"]}" font-family="{MONO}" font-size="12" font-weight="bold">{e(p["repo"])}</text>')
        for j, line in enumerate(wrap(p["desc"], 48)[:3]):
            b += f'<text x="18" y="{118+j*17}" fill="{P["board_sub"]}" font-family="{SANS}" font-size="12.5">{e(line)}</text>'
        sw = len(st) * 8 + 22
        b += (f'<rect x="18" y="{h-30}" width="{sw}" height="18" rx="2" fill="{pbg}"/>'
              f'<text x="{18+sw/2}" y="{h-17}" text-anchor="middle" fill="{pfg}" font-family="{MONO}" font-size="11" font-weight="bold" letter-spacing="1">{st}'
              + ('<animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/>' if st == "BOARDING" else "") +
              '</text>'
              f'<text x="{w-18}" y="{h-17}" text-anchor="end" fill="{P["board_grey"]}" font-family="{MONO}" font-size="11">{e(" · ".join(p["tags"]))}</text>')
        write(f"p-{p['slug']}.svg", svg(w, h, p["repo"], b))

    b = (f'<rect width="800" height="36" rx="6" fill="{P["brand"]}"/>'
         f'<text x="400" y="23" text-anchor="middle" fill="{P["brand_txt"]}" font-family="{SANS}" font-size="12" letter-spacing="2">'
         f'THANK YOU FOR FLYING WITH <tspan fill="{P["brand_accent"]}" font-weight="bold">NHKI0</tspan> · NEXT STOP: <tspan fill="{P["brand_accent"]}" font-weight="bold">THE NETHERLANDS</tspan> ✈ <tspan font-size="9.5" font-style="italic" letter-spacing="1" opacity=".6">(hopefully)</tspan></text>')
    write("footer.svg", svg(800, 36, "Thank you for flying with NhkI0", b))

    # live Archipelago dashboard button
    w, h = 395, 60
    b = (f'<rect width="{w}" height="{h}" rx="8" fill="{P["brand"]}"/>'
         f'<rect x="12" y="10" width="40" height="40" rx="8" fill="{P["paper"]}"/>'
         + archipelago_icon(32, 30, 15, gap=P["paper"]) +
         f'<text x="66" y="26" fill="{P["brand_accent"]}" font-family="{MONO}" font-size="10" font-weight="bold" letter-spacing="2">NOW FLYING · LIVE DASHBOARD</text>'
         f'<text x="66" y="46" fill="{P["brand_txt"]}" font-family="{SANS}" font-size="17" font-weight="bold">ap-dashboard.online</text>'
         f'<text x="{w-18}" y="38" text-anchor="end" fill="{P["brand_accent"]}" font-family="{SANS}" font-size="20" font-weight="bold">↗</text>')
    write("live-archipelago.svg", svg(w, h, "Archipelago Web Dashboard — live at ap-dashboard.online", b))

    bb, bl = P["badge"]
    badges = stack_icons_block()
    tc, tb = P["typing"]
    # Spacing: on GitHub every blank-line-separated block is a paragraph with a 16px margin, so blocks
    # sit 16px apart without any <br/>. One <br/> paragraph is added only before each section header.
    md = f"""<div align="center">

<img src="./assets/banner.svg" width="100%" alt="Boarding pass: Dopamine — Ostrava, Vilnius, Santiago, next stop the Netherlands" />

<a href="https://github.com/NhkI0">
  {typing(tc, None, "Inter", TYPE_LINES, dark_color=tb)}
</a>

[![Website](https://img.shields.io/badge/nguengant.fr-{bb}?style=flat-square&logo=firefoxbrowser&logoColor={bl})](https://nguengant.fr)
[![GitHub](https://img.shields.io/badge/NhkI0-{bb}?style=flat-square&logo=github&logoColor={bl})](https://github.com/NhkI0)

<br/>

<img src="./assets/h-stack.svg" width="100%" alt="Cargo — Stack" />

{badges}

<br/>

<img src="./assets/h-projects.svg" width="100%" alt="Departures — Projects" />

{project_grid("p-")}

<a href="https://ap-dashboard.online/"><img src="./assets/live-archipelago.svg" width="50%" alt="Archipelago Web Dashboard — live at ap-dashboard.online" /></a>

<br/>

<img src="./assets/h-stats.svg" width="100%" alt="Flight log — Stats" />

{stats_block()}

<br/>

<img src="./assets/footer.svg" width="100%" alt="Thank you for flying with NhkI0" />

</div>
"""
    (REPO / "README.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    # Clear old top-level SVGs so removed cards don't linger. assets/stats/ belongs to tools/stats.py.
    (REPO / "assets").mkdir(exist_ok=True)
    for f in (REPO / "assets").glob("*.svg"):
        f.unlink()
    boarding()
    print("README + assets written")
