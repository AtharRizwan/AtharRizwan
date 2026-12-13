"""Build assets/header.svg: a tmux pane that types a short session while a
pixel cat walks along its top edge (a nod to tmux-catwalk).

Edit SESSION or the sprites below and rerun:  python3 scripts/build_header.py
"""

from pathlib import Path

from svgkit import (BRIGHT, INK, INK_SOFT, LINE, MUTED, NAVY, PRIMARY, SKY,
                    SURFACE, FONT_FAMILY, esc, font_face_css, text_width)

OUT = Path(__file__).resolve().parent.parent / "assets" / "header.svg"

W = 880
WIN_Y = 46            # top edge of the window; the cat walks on it
PAD_X = 24
FONT = 15
LINE_H = 25
FIRST_BASELINE = WIN_Y + 36
STATUS_H = 26
CW = text_width("x", FONT)  # one character cell

PROMPT = [("athar@arch", BRIGHT, True), (":", INK_SOFT, False),
          ("~", SKY, False), ("$ ", INK_SOFT, False)]

# (command segments, output segments)
SESSION = [
    ([("whoami", INK)],
     [("Muhammad Athar", INK, True)]),
    ([("cat now.txt", INK)],
     [("Software engineer at Educative, working on the learning platform and Fenzo.ai", INK_SOFT, False)]),
    ([("ls ~/code", INK)],
     [("chess-analysis-engine/  tmux-catwalk/  nust-smart-banker/  lifely/", BRIGHT, True)]),
]

TYPE_SPEED = 0.07     # seconds per character
THINK = 0.5           # pause between prompt and typing
RUN = 0.35            # pause between typing and output
NEXT = 0.25           # pause between output and next prompt

STATUS_LEFT = " athar "
STATUS_WINDOWS = ["0:educative*", "1:nvim", "2:codeforces", "3:chess-engine"]
STATUS_RIGHT = " git:main "

# --- pixel cat -------------------------------------------------------------
# B body, D darker stripes and nose, E eye, . empty.  Facing right.
CAT_WALK_A = [
    "B...........B....B",
    "B...........BB..BB",
    "B...........BBBBBB",
    "BB..........BEBBEB",
    ".BBBBDBBDBBBBBDDBB",
    "..BBBDBBDBBBBBBBBB",
    "..BBBBBBBBBBBBB...",
    "..BBBBBBBBBBBBB...",
    "..BB.........BB...",
    ".BB...........BB..",
]
CAT_WALK_B = [
    ".B..........B....B",
    ".B..........BB..BB",
    "B...........BBBBBB",
    "B...........BEBBEB",
    "BBBBBDBBDBBBBBDDBB",
    "..BBBDBBDBBBBBBBBB",
    "..BBBBBBBBBBBBB...",
    "..BBBBBBBBBBBBB...",
    "...BB.......BB....",
    "...BB.......BB....",
]
CAT_SIT = [
    "............B....B",
    "............BB..BB",
    "............BBBBBB",
    "............BEBBEB",
    "............BBDDBB",
    ".........BBBBBBBB.",
    "........BBDBBDBBB.",
    "........BBDBBDBBB.",
    "..B.....BBBBBBBBB.",
    "...BBBBBBBBBBBB.BB",
]
PX = 4
CAT_COLORS = {"B": BRIGHT, "D": PRIMARY, "E": NAVY}
CAT_CYCLE = 20.0      # seconds for one pass, including the sit
CAT_SIT_FOR = 2.6
CAT_FROM, CAT_SIT_AT, CAT_TO = -60, 400, 1000
CAT_STEP = 0.36       # seconds for both walk frames


def sprite(rows, colors=CAT_COLORS) -> str:
    paths = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors:
                paths.setdefault(ch, []).append(f"M{x * PX} {y * PX}h{PX}v{PX}h-{PX}z")
    return "".join(f'<path fill="{colors[c]}" d="{"".join(d)}"/>' for c, d in paths.items())


def tspans(segments) -> str:
    out = []
    for seg in segments:
        text, color = seg[0], seg[1]
        bold = len(seg) > 2 and seg[2]
        weight = ' font-weight="700"' if bold else ""
        out.append(f'<tspan fill="{color}"{weight}>{esc(text)}</tspan>')
    return "".join(out)


def build() -> str:
    css = [font_face_css(), f"""
text{{font-family:{FONT_FAMILY},ui-monospace,monospace;font-size:{FONT}px}}
.st{{font-size:13px}}
.s{{animation:show .01s linear both}}
.cover{{visibility:hidden}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes vis{{from,to{{visibility:visible}}}}
@keyframes blink{{0%{{opacity:1}}50%{{opacity:0}}}}
"""]
    body = []
    prompt_w = text_width("".join(p[0] for p in PROMPT), FONT)
    cmd_x = PAD_X + prompt_w

    t = 0.25
    y = FIRST_BASELINE
    for i, (cmd, output) in enumerate(SESSION):
        n = sum(len(s[0]) for s in cmd)
        type_start = t + THINK
        type_end = type_start + n * TYPE_SPEED
        out_at = type_end + RUN
        dist = n * CW
        css.append(f"@keyframes t{i}{{from{{transform:translateX(0)}}to{{transform:translateX({dist:.1f}px)}}}}")
        body.append(
            f'<g class="s" style="animation-delay:{t:.2f}s">'
            f'<text x="{PAD_X}" y="{y}" xml:space="preserve">{tspans(PROMPT)}{tspans(cmd)}</text>'
            f'<g class="cover" style="animation:vis {out_at:.2f}s linear">'
            f'<g style="animation:t{i} {type_end - type_start:.2f}s steps({n},end) {type_start:.2f}s both">'
            f'<rect x="{cmd_x}" y="{y - 15}" width="{dist + CW:.1f}" height="20" fill="{NAVY}"/>'
            f'<rect x="{cmd_x}" y="{y - 13}" width="{CW:.1f}" height="17" fill="{BRIGHT}"/>'
            f'</g></g></g>'
        )
        y += LINE_H
        body.append(
            f'<text class="s" style="animation-delay:{out_at:.2f}s" x="{PAD_X}" y="{y}" '
            f'xml:space="preserve">{tspans(output)}</text>'
        )
        y += LINE_H
        t = out_at + NEXT

    # final prompt with a blinking cursor
    body.append(
        f'<g class="s" style="animation-delay:{t:.2f}s">'
        f'<text x="{PAD_X}" y="{y}" xml:space="preserve">{tspans(PROMPT)}</text>'
        f'<rect x="{cmd_x}" y="{y - 13}" width="{CW:.1f}" height="17" fill="{BRIGHT}" '
        f'style="animation:blink 1.1s steps(1,end) {t:.2f}s infinite"/></g>'
    )

    status_y = y + 20
    win_h = status_y + STATUS_H - WIN_Y
    height = WIN_Y + win_h + 2

    # status bar
    sc = text_width("x", 13)
    sb = [f'<rect x="0" y="{status_y}" width="{W}" height="{STATUS_H}" fill="{SURFACE}"/>']
    base = status_y + 17.5
    lw = len(STATUS_LEFT) * sc
    sb.append(f'<rect x="0" y="{status_y}" width="{lw:.1f}" height="{STATUS_H}" fill="{PRIMARY}"/>')
    sb.append(f'<text class="st" x="0" y="{base}" fill="{INK}" font-weight="700" xml:space="preserve">{esc(STATUS_LEFT)}</text>')
    x = lw + sc
    for w in STATUS_WINDOWS:
        active = w.endswith("*")
        ww = (len(w) + 2) * sc
        if active:
            sb.append(f'<rect x="{x:.1f}" y="{status_y + 4}" width="{ww:.1f}" height="{STATUS_H - 8}" rx="3" fill="{BRIGHT}"/>')
        weight = ' font-weight="700"' if active else ""
        sb.append(f'<text class="st" x="{x + sc:.1f}" y="{base}" fill="{NAVY if active else MUTED}"'
                  f'{weight}>{esc(w)}</text>')
        x += ww + sc
    rw = len(STATUS_RIGHT) * sc
    sb.append(f'<rect x="{W - rw:.1f}" y="{status_y}" width="{rw:.1f}" height="{STATUS_H}" fill="{PRIMARY}"/>')
    sb.append(f'<text class="st" x="{W - rw:.1f}" y="{base}" fill="{INK}" xml:space="preserve">{esc(STATUS_RIGHT)}</text>')
    host = "athar@arch "
    sb.append(f'<text class="st" x="{W - rw - len(host) * sc:.1f}" y="{base}" fill="{INK_SOFT}" xml:space="preserve">{esc(host)}</text>')

    # cat timing, as fractions of one cycle
    walk = CAT_CYCLE - CAT_SIT_FOR
    speed = (CAT_TO - CAT_FROM) / walk
    p_sit = (CAT_SIT_AT - CAT_FROM) / speed / CAT_CYCLE * 100
    p_up = p_sit + CAT_SIT_FOR / CAT_CYCLE * 100
    p_blink = (p_sit + p_up) / 2
    cat_h = len(CAT_SIT) * PX
    css.append(f"""
.cat{{transform:translateX({CAT_SIT_AT}px);animation:catmove {CAT_CYCLE}s linear infinite}}
.walk{{opacity:0;animation:walk {CAT_CYCLE}s steps(1,end) infinite}}
.sit{{animation:sit {CAT_CYCLE}s steps(1,end) infinite}}
.fa{{animation:fa {CAT_STEP}s steps(1,end) infinite}}
.fb{{opacity:0;animation:fb {CAT_STEP}s steps(1,end) infinite}}
.lid{{opacity:0;animation:lid {CAT_CYCLE}s steps(1,end) infinite}}
@keyframes catmove{{0%{{transform:translateX({CAT_FROM}px)}}{p_sit:.2f}%,{p_up:.2f}%{{transform:translateX({CAT_SIT_AT}px)}}100%{{transform:translateX({CAT_TO}px)}}}}
@keyframes walk{{0%{{opacity:1}}{p_sit:.2f}%{{opacity:0}}{p_up:.2f}%{{opacity:1}}}}
@keyframes sit{{0%{{opacity:0}}{p_sit:.2f}%{{opacity:1}}{p_up:.2f}%{{opacity:0}}}}
@keyframes fa{{0%{{opacity:1}}50%{{opacity:0}}}}
@keyframes fb{{0%{{opacity:0}}50%{{opacity:1}}}}
@keyframes lid{{0%{{opacity:0}}{p_blink - 0.8:.2f}%{{opacity:1}}{p_blink + 0.8:.2f}%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
""")
    lids = [(x, y) for y, row in enumerate(CAT_SIT) for x, ch in enumerate(row) if ch == "E"]
    lid_rows = ["".join("B" if (x, y) in lids else "." for x in range(len(CAT_SIT[0])))
                for y in range(len(CAT_SIT))]
    cat = (
        f'<g class="cat"><g transform="translate(0 {WIN_Y - cat_h})">'
        f'<g class="walk"><g class="fa">{sprite(CAT_WALK_A)}</g><g class="fb">{sprite(CAT_WALK_B)}</g></g>'
        f'<g class="sit">{sprite(CAT_SIT)}<g class="lid">{sprite(lid_rows)}</g></g>'
        f'</g></g>'
    )

    label = ("Terminal showing whoami: Muhammad Athar. now.txt: software engineer at Educative, "
             "working on the learning platform and Fenzo.ai. ls ~/code lists chess-analysis-engine, "
             "tmux-catwalk, nust-smart-banker and lifely. A pixel cat walks along the top of the window.")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" role="img" aria-label="{esc(label)}">'
        f'<title>{esc(label)}</title>'
        f'<style>{"".join(css)}</style>'
        f'<defs><clipPath id="win"><rect x="1" y="{WIN_Y}" width="{W - 2}" height="{win_h}" rx="10"/></clipPath></defs>'
        f'<rect x="1" y="{WIN_Y}" width="{W - 2}" height="{win_h}" rx="10" fill="{NAVY}"/>'
        f'<g clip-path="url(#win)">{"".join(body)}{"".join(sb)}</g>'
        f'<rect x="1" y="{WIN_Y}" width="{W - 2}" height="{win_h}" rx="10" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
        f'{cat}</svg>\n'
    )


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
