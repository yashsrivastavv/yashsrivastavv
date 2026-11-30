#!/usr/bin/env python3
"""Render the profile's animated SVGs: a calm game-menu look in violet.

    python3 scripts/render_svgs.py    # writes assets/{header,city,footer}-{dark,light}.svg

Every SVG is self-contained (inline CSS keyframes + SMIL), so it works through <img>.
Each figure is drawn twice, once per GitHub theme, and the README picks one with <picture>.
The foil is a gradient with a highlight band that drifts across it, like light on a foil.
"""
import datetime as dt, json, math, os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "assets")
W = 900

THEMES = {  # calm violet; levels are the city's block colours, quietest to busiest
    "dark": dict(bg="#0b0e14", panel="#11151f", line="#232a3d", text="#e7e9f3", muted="#9aa1b8",
                 faint="#586079", grid="#171c2a", acc="#a99dff", ink="#0b0e14",
                 foil=("#6f5fe8", "#8b7cff", "#d6d0ff"),
                 levels=("#1b2133", "#3b3470", "#5a4dc0", "#8b7cff", "#c8c0ff")),
    "light": dict(bg="#fbfbfe", panel="#f3f2fb", line="#dfdcf2", text="#1b1d2b", muted="#5c6078",
                  faint="#a0a3bb", grid="#eceaf7", acc="#5b4bd6", ink="#ffffff",
                  foil=("#5546cf", "#6f5fe8", "#b9b0ff"),
                  levels=("#e6e4f2", "#d9d4fb", "#ab9ff5", "#7c6cf0", "#5546cf")),
}

# ---- identity ------------------------------------------------------------------------
HANDLE = "yashsrivastavv"
NAME = "yash srivastava"
KICKER = "SENIOR SOFTWARE ENGINEER · NAUKRI.COM · INDIA"
TAGLINE = "building the scaffolding around ai agents."
ROWS = [("building", "ai harnesses · agents · evals"),
        ("plays", "fifa · gta · valorant"),
        ("based in", "india")]

FONT = "'JetBrains Mono','IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def foil_grad(t, fid, dur, angle, hold):
    a, b, c = t["foil"]
    return f"""<linearGradient id="{fid}" x1="0" y1="0" x2="1" y2="{angle}">
<stop offset="0" stop-color="{a}"/><stop offset=".36" stop-color="{b}"/><stop offset=".5" stop-color="{c}"/>
<stop offset=".64" stop-color="{b}"/><stop offset="1" stop-color="{a}"/>
<animateTransform class="smil" attributeName="gradientTransform" type="translate" values="-1 0;-1 0;1 0" keyTimes="0;{hold};1" dur="{dur}s" repeatCount="indefinite"/>
</linearGradient>"""


def svg(w, h, label, body, t, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<defs>{foil_grad(t, "foil", 7, .35, .45)}{foil_grad(t, "foilp", 9, .5, .5)}</defs>
<style>
text{{font-family:{FONT};fill:{t['text']};white-space:pre}}
.mu{{fill:{t['muted']}}} .fa{{fill:{t['faint']}}} .ac{{fill:{t['acc']}}} .ink{{fill:{t['ink']}}} .b{{font-weight:600}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes fill{{from{{transform:scaleX(0)}}}}
@keyframes breathe{{0%,100%{{opacity:.35}}50%{{opacity:.95}}}}
@keyframes drift{{0%{{transform:translateY(0);opacity:0}}20%{{opacity:.8}}100%{{transform:translateY(-44px);opacity:0}}}}
.cur{{animation:blink 1.1s step-end infinite}}
.fill{{animation:fill 1.6s cubic-bezier(.16,1,.3,1) both;transform-box:fill-box;transform-origin:0 50%}}
.breathe{{animation:breathe 4s ease-in-out infinite}}
.drift{{animation:drift 9s linear infinite}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.smil{{display:none}}}}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{t['bg']}" stroke="{t['line']}"/>
{body}
</svg>
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- header ---------------------------------------------------------------------------
def header(t):
    right = "PLAYER 1 · READY"
    b = [f'<line x1="0" y1="36" x2="{W}" y2="36" stroke="{t["line"]}"/>',
         f'<text x="26" y="23" font-size="12" class="b">{HANDLE}</text>',
         f'<text x="292" y="23" font-size="11" class="mu">~/README.md</text>',
         f'<circle cx="{864 - len(right) * 6.6:.0f}" cy="19" r="3.5" fill="url(#foil)" class="breathe"/>',
         f'<text x="874" y="23" font-size="11" class="mu" text-anchor="end">{right}</text>']
    # left panel: timezone + activity pulse (last 12 weeks of commits, refreshed daily)
    b.append(f'<text x="26" y="74" font-size="10" letter-spacing="1.5" class="fa">LOCAL TIME</text>')
    b.append(f'<text x="26" y="96" font-size="14" class="b">UTC+5:30 · IST</text>')
    b.append(f'<text x="26" y="140" font-size="10" letter-spacing="1.5" class="fa">ACTIVITY PULSE</text>')
    cal = calendar()
    weeks = [sum(n for _, n in cal[i:i + 7]) for i in range(0, len(cal), 7)][-12:] or [0]
    top = max(weeks) or 1
    px0, px1, py0, py1 = 26, 206, 158, 204
    pts = [(px0 + (px1 - px0) * i / max(1, len(weeks) - 1), py1 - (py1 - py0) * w / top) for i, w in enumerate(weeks)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    b.append(f'<line x1="{px0}" y1="{py1 + .5}" x2="{px1}" y2="{py1 + .5}" stroke="{t["line"]}" stroke-dasharray="2 4"/>')
    b.append(f'<polyline points="{line}" fill="none" stroke="url(#foil)" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>')
    ex, ey = pts[-1]
    b.append(f'<circle class="breathe" cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="none" stroke="{t["acc"]}"/>'
             f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3" fill="{t["acc"]}"/>')
    b.append(f'<text x="26" y="226" font-size="10" class="mu">last 12 weeks · {sum(weeks)} commits</text>')
    # the text block keeps its own layout and sits centred in the space right of the divider
    block = max(len(KICKER) * 7.6, len(NAME) * 21.6, len(TAGLINE) * 8.43 + 14)
    x = round(236 + (874 - 236 - block) / 2)
    mid = (px1 + x) / 2  # divider halfway between the activity panel and the text block
    b.append(f'<line x1="{mid:.1f}" y1="56" x2="{mid:.1f}" y2="238" stroke="{t["line"]}"/>')
    b.append(f'<text x="{x}" y="74" font-size="11" letter-spacing="1" class="mu">{KICKER}</text>')
    b.append(f'<text x="{x}" y="116" font-size="36">{NAME}</text>')
    b.append(f'<text x="{x}" y="146" font-size="14">{esc(TAGLINE)}</text>')
    b.append(f'<rect class="cur" x="{x + len(TAGLINE) * 8.43 + 6:.0f}" y="134" width="8" height="15" fill="url(#foil)"/>')
    for k, (lab, val) in enumerate(ROWS):
        y = 180 + k * 21
        b.append(f'<text x="{x}" y="{y}" font-size="12" class="fa">{lab}</text>')
        b.append(f'<text x="{x + 92}" y="{y}" font-size="12">{esc(val)}</text>')
    return svg(W, 262, f"{NAME}: building AI harnesses, agents and evals", "\n".join(b), t)


# ---- data-driven charts (refresh daily from data/github.json) ---------------------------
def calendar():
    try:
        cal = json.load(open(os.path.join(ROOT, "data", "github.json")))["calendar"]
    except (OSError, ValueError, KeyError):
        cal = []
    return [(dt.date.fromisoformat(d["date"]), d["count"]) for d in cal][-364:]


def streak(cal):
    best = cur = 0
    for _, n in cal:
        cur = cur + 1 if n else 0
        best = max(best, cur)
    return best


def best_month(cal):
    months = {}
    for d, n in cal:
        months[(d.year, d.month)] = months.get((d.year, d.month), 0) + n
    (y, m), n = max(months.items(), key=lambda kv: kv[1]) if months else ((2000, 1), 0)
    return dt.date(y, m, 1).strftime("%b").upper(), n


def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b_ = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b_ * f))


def city(t):
    cal = calendar()
    # pad so the first column starts on a Sunday, like GitHub's graph
    lead = (cal[0][0].weekday() + 1) % 7 if cal else 0
    days = [None] * lead + cal
    cols = math.ceil(len(days) / 7)
    cw, dx, dy = 13.2, 6.0, 8.0          # column width, depth offset per row
    ox, oy = 40, 126
    lv = t["levels"]
    nz = sorted(n for _, n in cal if n)
    q = [nz[int(len(nz) * f)] if nz else 1 for f in (.25, .5, .75)]
    level = lambda n: 0 if not n else 1 + sum(n > v for v in q)
    b = [f'<line x1="0" y1="32" x2="{W}" y2="32" stroke="{t["line"]}"/>',
         f'<text x="26" y="21" font-size="10" letter-spacing="1" class="mu">FIG. 02 · THE MAP</text>',
         f'<text x="874" y="21" font-size="10" class="fa" text-anchor="end">last 12 months · one block per day · taller = busier</text>']
    P = lambda c, r, h: (ox + c * cw + r * dx, oy + r * dy - h)
    poly = lambda pts, fill: '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="{fill}"/>'
    g = .14  # gap inside a tile
    today = None
    for r in range(7):
        for c in range(cols):
            i = c * 7 + r
            if i >= len(days) or days[i] is None:
                continue
            d, n = days[i]
            L_ = level(n)
            h = 0 if not n else 4 + min(n, 12) * 4.2
            col = lv[L_]
            c0, c1, r0, r1 = c + g, c + 1 - g, r + g, r + 1 - g
            top = [P(c0, r0, h), P(c1, r0, h), P(c1, r1, h), P(c0, r1, h)]
            if h:
                front = [P(c0, r1, h), P(c1, r1, h), P(c1, r1, 0), P(c0, r1, 0)]
                side = [P(c1, r0, h), P(c1, r1, h), P(c1, r1, 0), P(c1, r0, 0)]
                b.append(poly(side, shade(col, .55)))
                b.append(poly(front, shade(col, .75)))
            b.append(poly(top, col))
            if i == len(days) - 1:
                today = P(c + .5, r + .5, h)
    if today:
        tx, ty = today
        b.append(f'<circle class="breathe" cx="{tx:.1f}" cy="{ty:.1f}" r="9" fill="none" stroke="{t["acc"]}" stroke-width="1.5"/>'
                 f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="2.5" fill="{t["acc"]}"/>'
                 f'<text x="{tx + 4:.1f}" y="{ty - 16:.1f}" font-size="9" class="ac" text-anchor="end">you are here</text>')
    # month labels along the front edge
    seen = None
    for c in range(cols):
        i = c * 7
        dd = next((days[j] for j in range(i, min(i + 7, len(days))) if days[j]), None)
        if dd and dd[0].month != seen:
            seen = dd[0].month
            x, y = P(c, 7.6, 0)
            b.append(f'<text x="{x:.1f}" y="{y + 10:.1f}" font-size="9" class="fa">{dd[0].strftime("%b").lower()}</text>')
    busiest = max(cal, key=lambda dn: dn[1]) if cal else (dt.date.today(), 0)
    bm, bn = best_month(cal)
    stats = [("COMMITS", str(sum(n for _, n in cal))), ("ACTIVE DAYS", str(sum(1 for _, n in cal if n))),
             ("BUSIEST DAY", f"{busiest[0].strftime('%d %b').lower()} · {busiest[1]}"), ("LONGEST STREAK", f"{streak(cal)} days")]
    sw = (848 - 3 * 12) / 4
    for k, (lab, val) in enumerate(stats):
        x = 26 + k * (sw + 12)
        b.append(f'<text x="{x:.1f}" y="262" font-size="9" letter-spacing="1" class="fa">{lab}</text>')
        b.append(f'<text x="{x:.1f}" y="284" font-size="15" class="b">{val}</text>')
    b.append(f'<line x1="26" y1="244" x2="874" y2="244" stroke="{t["line"]}" stroke-dasharray="2 4"/>')
    return svg(W, 304, "the last 12 months of commits drawn as a small city, one block per day, taller blocks for busier days", "\n".join(b), t)


# ---- footer ---------------------------------------------------------------------------
def footer(t):
    b = [f'<text x="26" y="30" font-size="10" letter-spacing="1" class="mu">FIG. 03 · PROGRESS SAVED</text>',
         f'<text x="874" y="30" font-size="10" class="fa" text-anchor="end">see you next session</text>',
         f'<rect x="26" y="50" width="848" height="6" rx="3" fill="{t["grid"]}"/>',
         f'<rect class="fill" x="26" y="50" width="848" height="6" rx="3" fill="url(#foil)"/>',
         f'<text x="26" y="84" font-size="10" class="fa">autosave</text>',
         f'<g transform="translate(866 80)"><path d="M0 -6 A6 6 0 1 1 -6 0" fill="none" stroke="{t["acc"]}" stroke-width="1.6" stroke-linecap="round">'
         f'<animateTransform class="smil" attributeName="transform" type="rotate" values="0;360" dur="3s" repeatCount="indefinite"/></path></g>']
    return svg(W, 104, "progress saved, see you next session", "\n".join(b), t)


def main():
    os.makedirs(OUT, exist_ok=True)
    for theme, t in THEMES.items():
        for name, fn in (("header", header), ("city", city), ("footer", footer)):
            path = os.path.join(OUT, f"{name}-{theme}.svg")
            with open(path, "w") as f:
                f.write(fn(t))
            print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
