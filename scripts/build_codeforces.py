"""Render a Codeforces rating history chart as an SVG in the profile palette.

    python3 scripts/build_codeforces.py <handle> <out.svg>

Stdlib only. Exits non-zero, leaving any existing file untouched, if the
Codeforces API fails, so CI can keep the previous chart.
"""

import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from svgkit import (BRIGHT, INK, INK_SOFT, LINE, LINE_STRONG, MUTED, NAVY,
                    SKY, FONT_FAMILY, esc, font_face_css)

API = "https://codeforces.com/api/"
W, H = 880, 270
PLOT_L, PLOT_R, PLOT_T, PLOT_B = 58, 770, 74, 236

# Codeforces rank thresholds (lower bound, name). Drawn as blue bands that get
# deeper with rank instead of Codeforces's own rainbow.
RANKS = [
    (0, "newbie"), (1200, "pupil"), (1400, "specialist"), (1600, "expert"),
    (1900, "candidate master"), (2100, "master"), (2300, "intl. master"),
    (2400, "grandmaster"), (2600, "intl. grandmaster"), (3000, "legendary gm"),
]


def call(method: str, **params) -> object:
    url = API + method + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "profile-assets"})
    last = None
    for attempt, wait in enumerate((0, 5, 15)):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.load(resp)
        except urllib.error.HTTPError as e:
            # Codeforces answers bad requests with a JSON body and HTTP 400.
            try:
                body = json.load(e)
            except Exception:
                last = e
                continue
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            continue
        if body.get("status") == "OK":
            return body["result"]
        raise RuntimeError(f"{method}: {body.get('comment', 'API error')}")
    raise RuntimeError(f"{method}: {last}")


def render(handle: str, info: dict, history: list) -> str:
    pts = [(h["ratingUpdateTimeSeconds"], h["newRating"]) for h in history]
    t0, t1 = pts[0][0], pts[-1][0]
    if t1 == t0:
        t1 = t0 + 1
    # Since 2020 a new account's displayed rating climbs from 0 over its first
    # six contests. Scale the axis to the ratings after that so the real range
    # is readable; the early points are clipped at the bottom edge.
    settled = [r for _, r in pts[6:]] or [r for _, r in pts]
    r_lo = (min(settled) - 60) // 100 * 100
    r_hi = -(-(max(r for _, r in pts) + 60) // 100) * 100

    def X(t):
        return PLOT_L + (t - t0) / (t1 - t0) * (PLOT_R - PLOT_L)

    def Y(r):
        return PLOT_B - (r - r_lo) / (r_hi - r_lo) * (PLOT_B - PLOT_T)

    out = []
    # rank bands
    for i, (lo, name) in enumerate(RANKS):
        hi = RANKS[i + 1][0] if i + 1 < len(RANKS) else 10_000
        a, b = max(lo, r_lo), min(hi, r_hi)
        if a >= b:
            continue
        out.append(f'<rect x="{PLOT_L}" y="{Y(b):.1f}" width="{PLOT_R - PLOT_L}" '
                   f'height="{Y(a) - Y(b):.1f}" fill="{BRIGHT}" fill-opacity="{0.02 + 0.035 * i:.3f}"/>')
        out.append(f'<text class="lab" x="{PLOT_R + 10}" y="{(Y(a) + Y(b)) / 2 + 4:.1f}">{esc(name)}</text>')
        if r_lo < lo < r_hi:
            out.append(f'<line x1="{PLOT_L}" x2="{PLOT_R}" y1="{Y(lo):.1f}" y2="{Y(lo):.1f}" '
                       f'stroke="{LINE_STRONG}" stroke-dasharray="3 4"/>')
            out.append(f'<text class="lab" x="{PLOT_L - 8}" y="{Y(lo) + 4:.1f}" text-anchor="end">{lo}</text>')

    # year ticks
    y0 = datetime.fromtimestamp(t0, timezone.utc).year
    y1 = datetime.fromtimestamp(t1, timezone.utc).year
    for year in range(y0 + 1, y1 + 1):
        ts = datetime(year, 1, 1, tzinfo=timezone.utc).timestamp()
        x = X(ts)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{PLOT_T}" y2="{PLOT_B}" stroke="{LINE}"/>')
        out.append(f'<text class="lab" x="{x:.1f}" y="{PLOT_B + 18}" text-anchor="middle">{year}</text>')
    first = datetime.fromtimestamp(t0, timezone.utc).strftime("%b %Y")
    out.append(f'<text class="lab" x="{PLOT_L}" y="{PLOT_B + 18}">{first}</text>')

    line = "M" + " L".join(f"{X(t):.1f} {Y(r):.1f}" for t, r in pts)
    area = f"{line} L{X(pts[-1][0]):.1f} {PLOT_B} L{X(pts[0][0]):.1f} {PLOT_B} Z"
    out.append(f'<g clip-path="url(#plot)"><path class="area" d="{area}" fill="url(#fade)"/>')
    out.append(f'<path class="line" d="{line}" pathLength="1" fill="none" stroke="{BRIGHT}" '
               f'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></g>')

    # peak and latest
    pk = max(pts, key=lambda p: (p[1], -p[0]))
    px, py = X(pk[0]), Y(pk[1])
    anchor = "end" if px > PLOT_R - 90 else "start" if px < PLOT_L + 90 else "middle"
    out.append(f'<g class="dots"><circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{SKY}"/>'
               f'<text class="lab" x="{px:.1f}" y="{py - 10:.1f}" text-anchor="{anchor}" style="fill:{SKY}">peak {pk[1]}</text>')
    lx, ly = X(pts[-1][0]), Y(pts[-1][1])
    out.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="7" fill="{BRIGHT}" fill-opacity="0.25"/>'
               f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{BRIGHT}"/></g>')

    rating, rank = info.get("rating", pts[-1][1]), info.get("rank", "")
    max_rating, max_rank = info.get("maxRating", pk[1]), info.get("maxRank", "")
    summary = (
        f'<tspan fill="{MUTED}">now </tspan><tspan fill="{INK}" font-weight="700">{rating}</tspan>'
        f'<tspan fill="{MUTED}"> {esc(rank)}   peak </tspan><tspan fill="{SKY}" font-weight="700">{max_rating}</tspan>'
        f'<tspan fill="{MUTED}"> {esc(max_rank)}   </tspan><tspan fill="{INK}" font-weight="700">{len(pts)}</tspan>'
        f'<tspan fill="{MUTED}"> rated contests</tspan>'
    )
    label = (f"Codeforces rating history for {handle}: {len(pts)} rated contests, "
             f"current rating {rating} ({rank}), peak {max_rating} ({max_rank}).")

    css = font_face_css() + f"""
text{{font-family:{FONT_FAMILY},ui-monospace,monospace}}
.lab{{font-size:11px;fill:{MUTED}}}
.line{{stroke-dasharray:1;animation:draw 2.4s ease-out both}}
.area,.dots{{animation:fade .8s ease-out 1.9s both}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title><style>{css}</style>'
        f'<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BRIGHT}" stop-opacity="0.35"/>'
        f'<stop offset="1" stop-color="{BRIGHT}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="plot"><rect x="{PLOT_L - 4}" y="{PLOT_T - 4}" width="{PLOT_R - PLOT_L + 8}" '
        f'height="{PLOT_B - PLOT_T + 4}"/></clipPath></defs>'
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="10" fill="{NAVY}" stroke="{LINE}" stroke-width="1.5"/>'
        f'<text x="24" y="38" font-size="16" font-weight="700" fill="{INK}">Codeforces'
        f'<tspan fill="{INK_SOFT}" font-weight="400"> / {esc(handle)}</tspan></text>'
        f'<text x="{W - 24}" y="38" font-size="13" text-anchor="end" xml:space="preserve">{summary}</text>'
        f'{"".join(out)}</svg>\n'
    )


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    handle, out_path = sys.argv[1], sys.argv[2]
    try:
        info = call("user.info", handles=handle)[0]
        history = call("user.rating", handle=handle)
        if not history:
            raise RuntimeError("no rated contests")
        svg = render(handle, info, history)
    except Exception as e:  # keep the previous chart on any failure
        print(f"codeforces chart not updated: {e}", file=sys.stderr)
        return 1
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=out_dir, delete=False, suffix=".tmp", encoding="utf-8") as f:
        f.write(svg)
    os.replace(f.name, out_path)
    print(f"wrote {out_path}: {len(history)} contests, rating {info.get('rating')}, peak {info.get('maxRating')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
