"""Generates every image of the profile README in one visual system.

Static art (header, section titles, project cards, footer) is always written.
The stats card needs GITHUB_TOKEN; without it the existing card is kept.
"""

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "malospav")
OUT = Path(__file__).resolve().parent.parent / "assets"

# ── palette ────────────────────────────────────────────────────────────────
INK = "#0C0B0B"        # sumi ink
PANEL = "#121010"
LINE = "#2B2422"
WASHI = "#EDE6DA"      # paper white
MUTED = "#9C918A"
GOLD = "#C9A45C"
GOLD_DIM = "#7D6639"
SHU = "#D23A2F"        # vermilion
BLOOD = "#8E1420"

SERIF = "'Noto Serif JP','Yu Mincho','Hiragino Mincho ProN','Georgia','Times New Roman',serif"
SANS = "'Segoe UI',-apple-system,'Helvetica Neue',Arial,sans-serif"


def write(name: str, svg: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")


def frame_defs(uid: str) -> str:
    """Shared background: ink panel, faint seigaiha waves, soft vignette."""
    return f"""
  <defs>
    <pattern id="wave-{uid}" width="48" height="24" patternUnits="userSpaceOnUse">
      <g fill="none" stroke="{GOLD}" stroke-width="0.8">
        <circle cx="24" cy="24" r="22"/><circle cx="24" cy="24" r="15"/><circle cx="24" cy="24" r="8"/>
        <circle cx="0" cy="12" r="22"/><circle cx="0" cy="12" r="15"/><circle cx="0" cy="12" r="8"/>
        <circle cx="48" cy="12" r="22"/><circle cx="48" cy="12" r="15"/><circle cx="48" cy="12" r="8"/>
      </g>
    </pattern>
    <radialGradient id="vig-{uid}" cx="50%" cy="45%" r="75%">
      <stop offset="0" stop-color="#1A1514"/><stop offset="1" stop-color="{INK}"/>
    </radialGradient>
  </defs>"""


def corner_ornaments(w: int, h: int, inset: int = 14, size: int = 22) -> str:
    """Thin gold frame with stepped corners, like a lacquer box."""
    i, s = inset, size
    paths = [
        f"M{i},{i+s} V{i} H{i+s}", f"M{w-i-s},{i} H{w-i} V{i+s}",
        f"M{i},{h-i-s} V{h-i} H{i+s}", f"M{w-i-s},{h-i} H{w-i} V{h-i-s}",
    ]
    inner = i + 5
    return (
        f'<rect x="{i}" y="{i}" width="{w-2*i}" height="{h-2*i}" fill="none" stroke="{GOLD_DIM}" stroke-width="0.6" opacity="0.7"/>'
        + "".join(f'<path d="{p}" fill="none" stroke="{GOLD}" stroke-width="1.6"/>' for p in paths)
        + f'<rect x="{inner}" y="{inner}" width="{w-2*inner}" height="{h-2*inner}" fill="none" stroke="{GOLD_DIM}" stroke-width="0.4" opacity="0.45"/>'
    )


def hanko(x: float, y: float, size: float, char: str = "鬼", rot: float = -4) -> str:
    """Vermilion seal stamp."""
    r = size * 0.12
    return f"""
  <g transform="translate({x},{y}) rotate({rot})">
    <rect x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="{r}" fill="{SHU}"/>
    <rect x="{-size/2+4}" y="{-size/2+4}" width="{size-8}" height="{size-8}" rx="{r*0.6}" fill="none" stroke="{WASHI}" stroke-width="1.4" opacity="0.85"/>
    <text x="0" y="{size*0.2}" font-family="{SERIF}" font-size="{size*0.58}" font-weight="700" fill="{WASHI}" text-anchor="middle">{char}</text>
  </g>"""


# ── oni mask ───────────────────────────────────────────────────────────────
def oni_mask() -> str:
    """Front-facing oni mask in a 300x330 box (face centre x=150)."""
    return f"""
  <defs>
    <radialGradient id="skin" cx="50%" cy="42%" r="62%">
      <stop offset="0" stop-color="#C21D25"/><stop offset="0.65" stop-color="#8E1119"/><stop offset="1" stop-color="#4E070D"/>
    </radialGradient>
    <linearGradient id="horn" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#B89557"/><stop offset="0.55" stop-color="#E8D9B5"/><stop offset="1" stop-color="#F6EEDC"/>
    </linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F0D592"/><stop offset="1" stop-color="#B98B3E"/>
    </linearGradient>
    <radialGradient id="eye" cx="50%" cy="50%" r="60%">
      <stop offset="0" stop-color="#FFF1C4"/><stop offset="1" stop-color="#D9A947"/>
    </radialGradient>
  </defs>

  <!-- wild hair behind the face -->
  <g fill="#1B0C0C" stroke="#000" stroke-width="1">
    <path d="M42,140 C10,120 4,90 14,62 C22,92 36,104 52,110 C38,86 38,60 52,38 C54,70 66,86 80,92 Z"/>
    <path d="M258,140 C290,120 296,90 286,62 C278,92 264,104 248,110 C262,86 262,60 248,38 C246,70 234,86 220,92 Z"/>
    <path d="M40,190 C8,196 -4,230 6,262 C16,236 30,226 44,222 Z"/>
    <path d="M260,190 C292,196 304,230 294,262 C284,236 270,226 256,222 Z"/>
    <path d="M56,262 C34,286 34,314 50,330 C52,306 64,292 80,284 Z"/>
    <path d="M244,262 C266,286 266,314 250,330 C248,306 236,292 220,284 Z"/>
  </g>

  <!-- horns -->
  <g stroke="#3A2A14" stroke-width="1.6">
    <path d="M100,104 C84,76 64,52 56,10 C82,30 112,58 130,90 Z" fill="url(#horn)"/>
    <path d="M200,104 C216,76 236,52 244,10 C218,30 188,58 170,90 Z" fill="url(#horn)"/>
  </g>
  <g fill="none" stroke="#9B7A44" stroke-width="1.3" opacity="0.9">
    <path d="M92,86 C100,80 110,76 120,77"/><path d="M80,66 C88,60 96,57 104,57"/><path d="M70,44 C76,40 82,38 88,38"/>
    <path d="M208,86 C200,80 190,76 180,77"/><path d="M220,66 C212,60 204,57 196,57"/><path d="M230,44 C224,40 218,38 212,38"/>
  </g>

  <!-- face -->
  <path d="M150,72 C202,72 240,96 251,140 C263,170 268,202 258,234 C247,270 214,302 150,314 C86,302 53,270 42,234 C32,202 37,170 49,140 C60,96 98,72 150,72 Z"
        fill="url(#skin)" stroke="#1E0306" stroke-width="3"/>

  <!-- forehead creases -->
  <g fill="none" stroke="#3E050A" stroke-width="2.4" stroke-linecap="round">
    <path d="M114,108 C132,99 168,99 186,108"/><path d="M122,121 C138,114 162,114 178,121"/>
    <path d="M150,126 L150,142"/>
  </g>

  <!-- brows -->
  <g fill="url(#gold)" stroke="#4A3010" stroke-width="1">
    <path d="M70,150 C88,124 124,124 142,146 C126,141 98,145 76,164 Z"/>
    <path d="M230,150 C212,124 176,124 158,146 C174,141 202,145 224,164 Z"/>
  </g>
  <g fill="none" stroke="#8A6526" stroke-width="1" opacity="0.8">
    <path d="M82,146 L90,138"/><path d="M94,140 L102,133"/><path d="M106,136 L114,131"/><path d="M118,135 L126,133"/>
    <path d="M218,146 L210,138"/><path d="M206,140 L198,133"/><path d="M194,136 L186,131"/><path d="M182,135 L174,133"/>
  </g>

  <!-- eyes -->
  <g stroke="#1E0306" stroke-width="2">
    <path d="M84,174 C98,160 124,158 138,170 C126,184 100,186 84,174 Z" fill="url(#eye)"/>
    <path d="M216,174 C202,160 176,158 162,170 C174,184 200,186 216,174 Z" fill="url(#eye)"/>
  </g>
  <circle cx="114" cy="172" r="7" fill="#0B0505"/><circle cx="186" cy="172" r="7" fill="#0B0505"/>
  <circle cx="116.5" cy="169.5" r="2" fill="#FFF6DE"/><circle cx="188.5" cy="169.5" r="2" fill="#FFF6DE"/>

  <!-- cheek folds -->
  <g fill="none" stroke="#3E050A" stroke-width="2.4" stroke-linecap="round">
    <path d="M118,198 C108,214 104,228 108,242"/><path d="M182,198 C192,214 196,228 192,242"/>
    <path d="M74,204 C70,216 70,228 76,238"/><path d="M226,204 C230,216 230,228 224,238"/>
  </g>

  <!-- nose -->
  <path d="M138,170 C140,182 136,192 128,206 C130,216 140,218 150,214 C160,218 170,216 172,206 C164,192 160,182 162,170"
        fill="#A3161F" stroke="#2A0408" stroke-width="2"/>
  <ellipse cx="139" cy="208" rx="5" ry="3.4" fill="#1E0306"/><ellipse cx="161" cy="208" rx="5" ry="3.4" fill="#1E0306"/>

  <!-- mouth -->
  <path d="M96,238 C118,227 182,227 204,238 C199,270 176,288 150,288 C124,288 101,270 96,238 Z" fill="#140506" stroke="#1E0306" stroke-width="2.5"/>
  <path d="M104,239 C126,231 174,231 196,239 L192,249 C172,243 128,243 108,249 Z" fill="{WASHI}"/>
  <g stroke="#B8AE9D" stroke-width="1"><path d="M124,236 V246"/><path d="M137,234 V244"/><path d="M150,233 V243"/><path d="M163,234 V244"/><path d="M176,236 V246"/></g>
  <path d="M116,276 C134,285 166,285 184,276 L181,269 C165,276 135,276 119,269 Z" fill="{WASHI}"/>
  <!-- fangs -->
  <g fill="#F6EEDC" stroke="#6E6253" stroke-width="1">
    <path d="M110,244 L122,242 L116,268 Z"/><path d="M190,244 L178,242 L184,268 Z"/>
    <path d="M124,280 L136,279 L129,246 Z"/><path d="M176,280 L164,279 L171,246 Z"/>
  </g>

  <!-- chin crease + gold forehead jewel -->
  <path d="M128,300 C142,306 158,306 172,300" fill="none" stroke="#3E050A" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M150,84 L157,94 L150,104 L143,94 Z" fill="url(#gold)" stroke="#4A3010" stroke-width="1"/>
"""


def header() -> None:
    w, h = 1280, 460
    cx, cy = 250, 232
    vertical = "七転び八起き"
    vtext = "".join(
        f'<text x="1190" y="{118 + i*38}" font-family="{SERIF}" font-size="26" fill="{WASHI}" opacity="0.82" text-anchor="middle">{c}</text>'
        for i, c in enumerate(vertical)
    )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Oleksandr — oni header">
  {frame_defs("h")}
  <defs>
    <radialGradient id="sun" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{SHU}" stop-opacity="0.55"/><stop offset="0.7" stop-color="{BLOOD}" stop-opacity="0.35"/><stop offset="1" stop-color="{BLOOD}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="url(#vig-h)"/>
    <rect width="{w}" height="{h}" fill="url(#wave-h)" opacity="0.06"/>

    <!-- rising sun + rings behind the mask -->
    <circle cx="{cx}" cy="{cy}" r="200" fill="url(#sun)"/>
    <circle cx="{cx}" cy="{cy}" r="172" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="0.75"/>
    <circle cx="{cx}" cy="{cy}" r="164" fill="none" stroke="{GOLD_DIM}" stroke-width="0.6" stroke-dasharray="2 6" opacity="0.8"/>
    <g transform="translate({cx-150},{cy-170})">{oni_mask()}</g>

    <!-- divider -->
    <path d="M488,110 V350" stroke="{GOLD_DIM}" stroke-width="0.8"/>
    <path d="M488,224 l5,6 l-5,6 l-5,-6 z" fill="{GOLD}"/>

    <!-- identity -->
    <text x="530" y="140" font-family="{SANS}" font-size="13" letter-spacing="6" fill="{GOLD}">MALOSPAV  ·  GITHUB</text>
    <text x="526" y="230" font-family="{SERIF}" font-size="88" fill="{WASHI}" letter-spacing="1">Oleksandr</text>
    <text x="531" y="276" font-family="{SERIF}" font-size="24" letter-spacing="10" fill="{SHU}">オレクサンドル</text>
    <path d="M531,302 H611" stroke="{GOLD}" stroke-width="1.2"/>
    <text x="531" y="336" font-family="{SANS}" font-size="18" letter-spacing="1.5" fill="{MUTED}">Web developer  ·  Automation  ·  AI agents</text>

    <!-- vertical proverb + seal -->
    <path d="M1150,92 V370" stroke="{GOLD_DIM}" stroke-width="0.6" opacity="0.6"/>
    {vtext}
    {hanko(1190, 372, 46)}
    {corner_ornaments(w, h)}
  </g>
</svg>"""
    write("header.svg", svg)


def section(name: str, num: str, title: str, jp: str) -> None:
    w, h = 1280, 76
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
  <text x="4" y="52" font-family="{SERIF}" font-size="36" fill="{SHU}">{num}</text>
  <path d="M58,22 V56" stroke="{GOLD_DIM}" stroke-width="0.8"/>
  <text x="76" y="44" font-family="{SANS}" font-size="20" font-weight="600" letter-spacing="7" fill="#8A817B">{title.upper()}</text>
  <text x="77" y="64" font-family="{SERIF}" font-size="14" letter-spacing="5" fill="{GOLD}">{jp}</text>
  <path d="M{110 + len(title)*21},38 H1258" stroke="{GOLD_DIM}" stroke-width="0.8" opacity="0.7"/>
  <path d="M1268,38 l6,-6 l6,6 l-6,6 z" fill="none" stroke="{GOLD}" stroke-width="1"/>
</svg>"""
    write(f"sec-{name}.svg", svg)


def project_card(name: str, title: str, jp: str, lines: list[str], tags: list[str], lang: str) -> None:
    w, h = 620, 210
    desc = "".join(
        f'<text x="40" y="{116 + i*24}" font-family="{SANS}" font-size="16" fill="{MUTED}">{t}</text>'
        for i, t in enumerate(lines)
    )
    x = 40
    pills = ""
    for t in tags:
        tw = 14 + len(t) * 8
        pills += (f'<rect x="{x}" y="164" width="{tw}" height="24" rx="12" fill="none" stroke="{LINE}" stroke-width="1"/>'
                  f'<text x="{x + tw/2}" y="180.5" font-family="{SANS}" font-size="12" letter-spacing="1" fill="{MUTED}" text-anchor="middle">{t}</text>')
        x += tw + 8
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
  {frame_defs(name)}
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#vig-{name})" stroke="{LINE}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#wave-{name})" opacity="0.04"/>
  <rect x="0" y="34" width="3" height="56" fill="{SHU}"/>
  <text x="40" y="48" font-family="{SERIF}" font-size="13" letter-spacing="5" fill="{GOLD}">{jp}</text>
  <text x="40" y="84" font-family="{SERIF}" font-size="32" fill="{WASHI}">{title}</text>
  {desc}
  {pills}
  <circle cx="{w-118}" cy="176" r="5" fill="{SHU}"/>
  <text x="{w-106}" y="181" font-family="{SANS}" font-size="13" fill="{MUTED}">{lang}</text>
  <g transform="translate({w-52},44)" fill="none" stroke="{GOLD}" stroke-width="1.4">
    <circle r="16" stroke="{GOLD_DIM}"/><path d="M-5,5 L5,-5 M-3,-5 H5 V3"/>
  </g>
</svg>"""
    write(f"card-{name}.svg", svg)


def footer() -> None:
    w, h = 1280, 150
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Thank you">
  <path d="M120,60 H560" stroke="{GOLD_DIM}" stroke-width="0.8"/><path d="M720,60 H1160" stroke="{GOLD_DIM}" stroke-width="0.8"/>
  <path d="M560,60 l6,-6 l6,6 l-6,6 z" fill="{GOLD}"/><path d="M708,60 l6,-6 l6,6 l-6,6 z" fill="{GOLD}"/>
  {hanko(640, 60, 50, "鬼", 0)}
  <text x="640" y="122" font-family="{SERIF}" font-size="18" letter-spacing="8" fill="{WASHI}" text-anchor="middle">ありがとう</text>
  <text x="640" y="144" font-family="{SANS}" font-size="12" letter-spacing="5" fill="{MUTED}" text-anchor="middle">THANK YOU FOR VISITING</text>
</svg>"""
    write("footer.svg", svg)


# ── stats ──────────────────────────────────────────────────────────────────
QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date weekday } } }
    }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
  }
}"""


def fetch(token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def streaks(days: list[dict]) -> tuple[int, int]:
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur = 0
    seq = list(days)
    if seq and seq[-1]["contributionCount"] == 0:   # today not yet counted
        seq = seq[:-1]
    for d in reversed(seq):
        if not d["contributionCount"]:
            break
        cur += 1
    return cur, best


def stats(user: dict) -> None:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    cur, best = streaks(days)
    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])

    langs: dict[str, int] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]

    w, h = 1280, 470
    figures = [
        (f"{cal['totalContributions']}", "CONTRIBUTIONS", "貢献"),
        (f"{user['contributionsCollection']['totalCommitContributions']}", "COMMITS", "記録"),
        (f"{cur}", "CURRENT STREAK", "連続"),
        (f"{best}", "LONGEST STREAK", "最長"),
        (f"{repos['totalCount']}", "PUBLIC REPOS", "作品"),
    ]
    col = (w - 80) / len(figures)
    figs = ""
    for i, (v, label, jp) in enumerate(figures):
        x = 40 + col * i + col / 2
        figs += (f'<text x="{x}" y="104" font-family="{SERIF}" font-size="48" fill="{WASHI}" text-anchor="middle">{v}</text>'
                 f'<text x="{x}" y="132" font-family="{SANS}" font-size="11" letter-spacing="4" fill="{MUTED}" text-anchor="middle">{label}</text>'
                 f'<text x="{x}" y="54" font-family="{SERIF}" font-size="13" letter-spacing="4" fill="{GOLD}" text-anchor="middle">{jp}</text>')
        if i:
            figs += f'<path d="M{40 + col*i},50 V136" stroke="{LINE}" stroke-width="1"/>'

    # heatmap
    cell, gap = 15, 4
    gw = len(weeks) * (cell + gap) - gap
    ox, oy = (w - gw) / 2, 200
    maxc = max((d["contributionCount"] for d in days), default=0) or 1
    shades = ["#1C1817", "#4F1017", "#7E141D", "#B01D26", SHU]
    cells, months, last_month = "", "", None
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            c = d["contributionCount"]
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / maxc + 0.5))
            x, y = ox + wi * (cell + gap), oy + d["weekday"] * (cell + gap)
            cells += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{shades[lvl]}"/>'
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7:
            months += f'<text x="{ox + wi*(cell+gap)}" y="{oy-12}" font-family="{SANS}" font-size="11" letter-spacing="2" fill="{MUTED}">{first.strftime("%b").upper()}</text>'
            last_month = first.month
    legend = "".join(f'<rect x="{w-40-5*19+i*19}" y="{oy+7*(cell+gap)+10}" width="{cell}" height="{cell}" rx="3" fill="{s}"/>' for i, s in enumerate(shades))
    legend += (f'<text x="{w-40-5*19-10}" y="{oy+7*(cell+gap)+22}" font-family="{SANS}" font-size="11" fill="{MUTED}" text-anchor="end">less</text>'
               f'<text x="{w-34}" y="{oy+7*(cell+gap)+22}" font-family="{SANS}" font-size="11" fill="{MUTED}">more</text>')

    # language bar
    lang_colors = [SHU, GOLD, WASHI, "#7E141D", "#6F6660"]
    by = 400
    bar, lx, leg, legx = "", 40.0, "", 40.0
    for i, (name, size) in enumerate(top):
        pw = (w - 80) * size / sum(s for _, s in top)
        bar += f'<rect x="{lx}" y="{by}" width="{max(pw-3, 1)}" height="6" fill="{lang_colors[i]}"/>'
        lx += pw
        pct = 100 * size / total
        label = f"{name}  {pct:.0f}%"
        leg += (f'<circle cx="{legx+5}" cy="{by+34}" r="5" fill="{lang_colors[i]}"/>'
                f'<text x="{legx+16}" y="{by+38.5}" font-family="{SANS}" font-size="13" fill="{MUTED}">{label}</text>')
        legx += 40 + len(label) * 7.5

    updated = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y").upper()
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub activity of {USER}">
  {frame_defs("s")}
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="url(#vig-s)" stroke="{LINE}"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="url(#wave-s)" opacity="0.04"/>
  {figs}
  <path d="M40,160 H{w-40}" stroke="{LINE}" stroke-width="1"/>
  {months}{cells}{legend}
  <text x="40" y="{oy+7*(cell+gap)+22}" font-family="{SANS}" font-size="11" letter-spacing="3" fill="{MUTED}">LAST 12 MONTHS  ·  UPDATED {updated}</text>
  <text x="40" y="{by-14}" font-family="{SANS}" font-size="11" letter-spacing="4" fill="{MUTED}">LANGUAGES</text>
  <text x="168" y="{by-14}" font-family="{SERIF}" font-size="12" letter-spacing="4" fill="{GOLD}">言語</text>
  {bar}{leg}
</svg>"""
    write("stats.svg", svg)


def main() -> None:
    header()
    section("about", "壱", "About", "自己紹介")
    section("arsenal", "弐", "Arsenal", "武器")
    section("works", "参", "Works", "作品")
    section("record", "肆", "Record", "修行の記録")
    project_card("claude-notifier", "Claude-notifier", "鈴の精霊 · THE BELL SPIRIT",
                 ["Desktop notifications for Claude Code —", "know the moment an agent finishes or needs you."],
                 ["WINDOWS", "CLI", "HOOKS"], "PowerShell")
    project_card("daler-birthday", "daler-birthday", "祝いの灯 · LANTERN OF CELEBRATION",
                 ["A small animated greeting page,", "hand-crafted with care."],
                 ["WEB", "ANIMATION"], "HTML")
    footer()
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        stats(fetch(token))
    else:
        print("GITHUB_TOKEN not set — stats card left unchanged")


if __name__ == "__main__":
    main()
