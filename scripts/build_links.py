"""Build assets/links/<id>.svg: one small navy button per profile link, in the
style of the header, stack panel and Codeforces chart.

Each button is its own image so the README can wrap it in its own <a>.
Edit LINKS and rerun:  python3 scripts/build_links.py
"""

from pathlib import Path

from svgkit import (BRIGHT, INK, INK_SOFT, LINE, MUTED, NAVY, FONT_FAMILY,
                    esc, font_face_css, icon_path, text_width)

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "links"

# (file id, name, handle, icon) where icon is a Simple Icons slug, or
# "globe" / "envelope" (drawn below), or "text:<mark>" for a text mark.
LINKS = [
    ("codeforces", "Codeforces", "Ashborn126", "codeforces"),
    ("leetcode", "LeetCode", "atharrizwan234", "leetcode"),
    ("codechef", "CodeChef", "atharrizwan234", "codechef"),
    ("website", "Website", "athar-rizwan.dev", "globe"),
    # Simple Icons no longer ships the LinkedIn logo, so a text mark stands in.
    ("linkedin", "LinkedIn", "Muhammad Athar", "text:in"),
    ("email", "Email", "atharrizwan234@gmail.com", "envelope"),
]

H = 40
ICON = 18
ICON_X = 12
TEXT_X = 40
PAD_R = 14
FONT = 13

# Plain stroke icons in a 24x24 box for links that are not brands.
DRAWN = {
    "globe": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/>'
             '<path d="M3 12h18"/>',
    "envelope": '<rect x="3" y="5" width="18" height="14" rx="2"/>'
                '<path d="M3.5 6.5 12 13l8.5-6.5"/>',
}


def icon_svg(icon: str) -> str:
    top = (H - ICON) / 2
    s = ICON / 24
    if icon.startswith("text:"):
        return (f'<text class="mark" x="{ICON_X + ICON / 2}" y="{H / 2 + 5}">'
                f'{esc(icon[5:])}</text>')
    move = f'transform="translate({ICON_X} {top}) scale({s})"'
    if icon in DRAWN:
        return (f'<g {move} fill="none" stroke="{BRIGHT}" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round">{DRAWN[icon]}</g>')
    return f'<path {move} fill="{BRIGHT}" d="{icon_path(icon)}"/>'


def build(name: str, handle: str, icon: str) -> str:
    w = TEXT_X + text_width(f"{name} / {handle}", FONT) + PAD_R
    label = f"{name}: {handle}"
    css = font_face_css() + f"""
text{{font-family:{FONT_FAMILY},ui-monospace,monospace;font-size:{FONT}px}}
.mark{{font-size:15px;font-weight:700;fill:{BRIGHT};text-anchor:middle}}
"""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{H}" '
        f'viewBox="0 0 {w:.0f} {H}" role="img" aria-label="{esc(label)}">'
        f'<title>{esc(label)}</title><style>{css}</style>'
        f'<rect x="0.75" y="0.75" width="{w - 1.5:.1f}" height="{H - 1.5}" rx="8" '
        f'fill="{NAVY}" stroke="{LINE}" stroke-width="1.5"/>'
        f'{icon_svg(icon)}'
        f'<text x="{TEXT_X}" y="{H / 2 + 4.5}" xml:space="preserve">'
        f'<tspan fill="{INK}" font-weight="700">{esc(name)}</tspan>'
        f'<tspan fill="{MUTED}"> / </tspan>'
        f'<tspan fill="{INK_SOFT}">{esc(handle)}</tspan></text></svg>\n'
    )


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for file_id, name, handle, icon in LINKS:
        out = OUT_DIR / f"{file_id}.svg"
        out.write_text(build(name, handle, icon), encoding="utf-8")
        print(f"wrote {out.relative_to(OUT_DIR.parent.parent)}")
