"""GitHub stats cards in the README's navy & gold boarding-pass style.

Run:  python tools/stats.py   -> fetches your public stats and writes assets/stats/stats.svg and languages.svg

Run daily by .github/workflows/stats.yml. Uses only public data: the GitHub REST API (repos, languages,
search) and the public contribution calendar on github.com/users/<user>/contributions. Set GITHUB_TOKEN
for higher rate limits (the workflow does this automatically).
"""
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
import json
import os
import re

USER = "NhkI0"
OUT = Path(__file__).resolve().parent.parent / "assets" / "stats"
# Notebook files store outputs and images, so their byte size says little about code written.
EXCLUDE_FROM_CODE_SHARE = {"Jupyter Notebook"}

# ---- palette: same navy & gold as the README (tools/readme.py) ----
NAVY, GOLD, WHITE, SUB, GREY = "#13205a", "#f2c14e", "#ffffff", "#aab3d6", "#7f8bbd"
MONO = "'JetBrains Mono', 'SF Mono', Consolas, Menlo, 'DejaVu Sans Mono', monospace"
SANS = "'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', sans-serif"


def e(s):
    return escape(str(s))


# =====================================================================================
# Data
# =====================================================================================
def _get(url, raw=False):
    headers = {"User-Agent": "readme-stats-script", "Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and url.startswith("https://api.github.com"):
        headers["Authorization"] = f"Bearer {tok}"
    with urlopen(Request(url, headers=headers), timeout=30) as r:
        body = r.read().decode("utf-8")
    return body if raw else json.loads(body)


def _search_count(kind, q):
    return _get(f"https://api.github.com/search/{kind}?q={quote(q)}&per_page=1")["total_count"]


def _calendar(user):
    """Parse the public contribution calendar: {date: count} for the last ~12 months."""
    html = _get(f"https://github.com/users/{user}/contributions", raw=True)
    days = {m.group(2): m.group(1) for m in re.finditer(r'data-date="([\d-]+)"\s+id="([^"]+)"', html)}
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', html):
        if m.group(1) in days:
            n = re.match(r"\s*(\d+)", m.group(2).replace(",", ""))
            counts[days[m.group(1)]] = int(n.group(1)) if n else 0
    return dict(sorted(counts.items()))


def fetch(user=USER):
    year = date.today().year
    u = _get(f"https://api.github.com/users/{user}")
    repos = _get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner")
    own = [r for r in repos if not r["fork"]]
    langs = Counter()
    for r in own:
        langs.update(_get(r["languages_url"]))
    cal = _calendar(user)
    longest = run = 0
    for day in sorted(cal):
        run = run + 1 if cal[day] else 0
        longest = max(longest, run)
    return {
        "year": year, "since": int(u["created_at"][:4]),
        "repos": len(own), "stars": sum(r["stargazers_count"] for r in own),
        "code": {k: v for k, v in langs.most_common() if k not in EXCLUDE_FROM_CODE_SHARE},
        "commits_total": _search_count("commits", f"author:{user}"),
        "commits_year": _search_count("commits", f"author:{user} author-date:>={year}-01-01"),
        "prs": _search_count("issues", f"type:pr author:{user}"),
        "issues": _search_count("issues", f"type:issue author:{user}"),
        "contrib": sum(cal.values()), "longest": longest,
    }


# =====================================================================================
# Drawing
# =====================================================================================
PAD = 5  # transparent side margin, same as tools/readme.py, so the cards line up with the rest


def svg(w, h, label, body, pad=PAD):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2*pad}" height="{h}" viewBox="{-pad} 0 {w + 2*pad} {h}" '
            f'role="img" aria-label="{e(label)}"><title>{e(label)}</title>{body}</svg>\n')


def card(w, h):
    return f'<rect width="{w}" height="{h}" rx="8" fill="{NAVY}"/>'


def label(x, y, text, color=GREY, anchor="start", size=10):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="{MONO}" '
            f'font-size="{size}" letter-spacing="2">{e(text)}</text>')


def hbar(x, y, w, h, color=GOLD, r=3):
    """Horizontal bar: square at the baseline (left), rounded data end (right)."""
    if w <= 0:
        return ""
    r = min(r, w, h / 2)
    return (f'<path d="M{x:.1f} {y:.1f}H{x+w-r:.1f}Q{x+w:.1f} {y:.1f} {x+w:.1f} {y+r:.1f}V{y+h-r:.1f}'
            f'Q{x+w:.1f} {y+h:.1f} {x+w-r:.1f} {y+h:.1f}H{x:.1f}Z" fill="{color}"/>')


def fmt(n):
    return f"{n:,}"


def top_n(counter, n):
    """Top n-1 items plus an 'Other' row."""
    items = list(counter.items())
    if len(items) <= n:
        return items
    return items[:n - 1] + [("Other", sum(v for _, v in items[n - 1:]))]


def stats_card(d):
    W, H = 395, 210
    b = card(W, H) + label(18, 28, "FLIGHT LOG · TOTALS") + label(W - 18, 28, f"SINCE {d['since']}", anchor="end")
    metrics = [("CONTRIBUTIONS · 12 MO", fmt(d["contrib"])), ("ISSUES", fmt(d["issues"])),
               (f"COMMITS · {d['year']}", fmt(d["commits_year"])), ("STARS EARNED", fmt(d["stars"])),
               ("COMMITS · ALL TIME", fmt(d["commits_total"])), ("PUBLIC REPOS", fmt(d["repos"])),
               ("PULL REQUESTS", fmt(d["prs"])), ("LONGEST STREAK", f"{d['longest']} days")]
    for i, (k, v) in enumerate(metrics):
        cx, cy = (18 if i % 2 == 0 else 206), 60 + (i // 2) * 36
        b += label(cx, cy, k, size=9) + (f'<text x="{cx}" y="{cy+19}" fill="{GOLD if i == 0 else WHITE}" font-family="{SANS}" '
                                         f'font-size="18" font-weight="bold">{e(v)}</text>')
    return svg(W, H, "GitHub stats", b)


def languages_card(d):
    W, H = 395, 210
    rows = top_n(d["code"], 6)
    total = sum(d["code"].values()) or 1
    mx = max((v for _, v in rows), default=1) or 1
    b = card(W, H) + label(18, 28, "TOP LANGUAGES · BY CODE") + label(W - 18, 28, "EXCL. NOTEBOOKS", anchor="end")
    x0, y0, step, name_w, bar_w = 18, 50, 25, 116, 191
    for i, (name, v) in enumerate(rows):
        y = y0 + i * step
        pct = f"{100 * v / total:.1f}%"
        b += f'<text x="{x0}" y="{y+11}" fill="{WHITE}" font-family="{SANS}" font-size="12">{e(name)}</text>'
        b += f'<g><title>{e(name)}: {pct}</title>{hbar(x0 + name_w, y + 1, bar_w * v / mx, 12)}</g>'
        b += (f'<text x="{x0 + name_w + bar_w + 50}" y="{y+11}" text-anchor="end" fill="{SUB}" font-family="{MONO}" '
              f'font-size="11">{pct}</text>')
    return svg(W, H, "Top languages by code", b)


def readme_block():
    # one line, no whitespace between the pair: the gap comes from the SVGs' own side margins
    return ('<img width="50%" src="./assets/stats/stats.svg" alt="GitHub stats" />'
            '<img width="50%" src="./assets/stats/languages.svg" alt="Top languages by code" />')


if __name__ == "__main__":
    data = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stats.svg").write_text(stats_card(data), encoding="utf-8")
    (OUT / "languages.svg").write_text(languages_card(data), encoding="utf-8")
    print("stats written")
