"""Build assets/stack.svg: the tech stack as a navy panel of blue logos,
one row per group, matching the header and the Codeforces chart.

Logos come from Simple Icons (CC0), stored in scripts/icons/<slug>.svg.
To add a tool, drop its file from
https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/<slug>.svg into
scripts/icons/, add it to STACK and rerun:  python3 scripts/build_stack.py
"""

import re
from pathlib import Path

from svgkit import (BRIGHT, INK_SOFT, LINE, MUTED, NAVY, FONT_FAMILY, esc,
                    font_face_css)

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets" / "stack.svg"
ICONS = ROOT / "icons"

# (group, [(name, Simple Icons slug or None for a text mark)])
STACK = [
    ("work", [("TypeScript", "typescript"), ("Flask", "flask"),
              ("Google Cloud", "googlecloud"), ("LangChain", "langchain")]),
    ("ml", [("Python", "python"), ("PyTorch", "pytorch"), ("TensorFlow", "tensorflow")]),
    ("llm", [("Hugging Face", "huggingface"), ("Qdrant", "qdrant"),
             ("Ollama", "ollama"), ("llama.cpp", None)]),
    ("web", [("React", "react"), ("Node.js", "nodedotjs"), ("Django", "django"),
             ("FastAPI", "fastapi"), ("Flutter", "flutter"), ("Firebase", "firebase")]),
    ("setup", [("Arch Linux", "archlinux"), ("Neovim", "neovim"),
               ("tmux", "tmux"), ("Docker", "docker")]),
]
TEXT_MARK = {"llama.cpp": ".cpp"}   # tools without a logo

W = 880
PAD_TOP = 26
PAD_BOTTOM = 22
ROW_H = 68
LABEL_X = 24
CELL_X0 = 120
CELL_W = 118
ICON = 28


def icon_path(slug: str) -> str:
    svg = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    m = re.search(r'<path d="([^"]+)"', svg)
    if not m:
        raise SystemExit(f"no path in {slug}.svg")
    return m.group(1)


def build() -> str:
    out = []
    for r, (group, tools) in enumerate(STACK):
        top = PAD_TOP + r * ROW_H
        mid = top + ICON / 2
        out.append(f'<text class="grp" x="{LABEL_X}" y="{mid + 4.5:.1f}">{esc(group)}/</text>')
        for i, (name, slug) in enumerate(tools):
            cx = CELL_X0 + i * CELL_W + CELL_W / 2
            if slug:
                s = ICON / 24
                out.append(f'<path transform="translate({cx - ICON / 2:.1f} {top}) scale({s:.4f})" '
                           f'fill="{BRIGHT}" d="{icon_path(slug)}"/>')
            else:
                out.append(f'<text class="mark" x="{cx:.1f}" y="{mid + 5.5:.1f}">{esc(TEXT_MARK[name])}</text>')
            out.append(f'<text class="name" x="{cx:.1f}" y="{top + ICON + 18}">{esc(name)}</text>')

    height = PAD_TOP + (len(STACK) - 1) * ROW_H + ICON + 18 + PAD_BOTTOM
    label = "Tech stack. " + " ".join(
        f"{g}: {', '.join(n for n, _ in tools)}." for g, tools in STACK)
    css = font_face_css() + f"""
text{{font-family:{FONT_FAMILY},ui-monospace,monospace}}
.grp{{font-size:13px;fill:{MUTED}}}
.name{{font-size:11px;fill:{INK_SOFT};text-anchor:middle}}
.mark{{font-size:15px;font-weight:700;fill:{BRIGHT};text-anchor:middle}}
"""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" role="img" aria-label="{esc(label)}">'
        f'<title>{esc(label)}</title><style>{css}</style>'
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{height - 1.5}" rx="10" '
        f'fill="{NAVY}" stroke="{LINE}" stroke-width="1.5"/>'
        f'{"".join(out)}</svg>\n'
    )


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
