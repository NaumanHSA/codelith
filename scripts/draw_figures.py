"""
Draw the figures in the README and the docs: `docs/assets/*.svg`.

    pip install -e ".[docs]"
    python scripts/draw_figures.py

They were PNGs nobody could edit, so they went on saying "four apps" after there were
five. The words are data here: change them below and run this again.

Text is drawn as outlines from the studio's own bundled fonts. An SVG shown through
`<img>`, which is how GitHub and the docs show these, cannot load a font, and falling
back to whatever the reader has would move every label. Colours are the studio's tokens
(`ui/src/styles/theme.css`). Motion is CSS inside the file and stops for a reader who
asks for less of it.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "ui" / "src" / "assets" / "fonts"
OUT = ROOT / "docs" / "assets"

PAPER, PANEL, SUNK = "#0b0b0d", "#121215", "#18181c"
INK, MID, DIM = "#ececee", "#a3a3ad", "#83838f"
RULE, HOT, HOT_INK, HOT_EDGE, HOT_WASH = "#26262c", "#ff6b35", "#ff8a5c", "#6b3420", "#2a1610"
OK = "#3ecf8e"

STYLE = """
.flow{stroke-dasharray:5 7;animation:flow 1.6s linear infinite}
.pulse{stroke-dasharray:14 400;stroke-dashoffset:14;animation:pulse 4.8s ease-in-out infinite}
.caret{animation:blink 1.1s steps(1) infinite}
@keyframes flow{to{stroke-dashoffset:-24}}
@keyframes pulse{0%{stroke-dashoffset:14}55%,100%{stroke-dashoffset:-386}}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){.flow,.pulse,.caret{animation:none}.pulse{opacity:0}}
"""

MARK = (
    ("#E85A26", "m52.6 142.8c-1.4-0.6-12.6-4.8-20.2-7.4-2.8-1.1-5.2-4.3-5.2-8.4v-92.6c0-5.5 3.6-10.5 8.1-11.7l58.7-15.3c1.4-0.4 3.4-0.4 4.8-0.1l14.4 4.6 0.3 0.1-56.4 16.2c-5.3 1.4-10 6.7-10 13.5v93.1c0 4.5 2 7.2 5.5 8z"),
    (HOT, "m114.6 124.3-56.4 16.1c-4.2 1-8-1.5-8-6v-92.4c0-5 3.7-9.7 8-11.1l56.4-15.9c4.6-1.4 8 1.3 8 6.1v91.9c0.1 5.4-3.4 10.2-8 11.3z"),
    ("#fff", "m74.8 62.3-14.4 17.4c-0.7 0.9-1.1 1.8-1 2.8s0.3 1.8 1.1 2.3l14.5 10.4v-8.1l-8.7-6.3 8.6-10.3v-8.2h-0.1z"),
    ("#fff", "M77.9 97 83.6 95.4 93.1 54.2 87.1 55.9z"),
    ("#fff", "m111 66.6-14.9-10.3v8.4l8.7 6.3-8.7 10.2v8.2l15-17.4c1.7-1.8 1.8-4.4-0.1-5.4z"),
)


@lru_cache
def _font(name: str) -> TTFont:
    return TTFont(FONTS / f"{name}-latin.woff2")


@lru_cache
def _glyphs(name: str, weight: int):
    return _font(name).getGlyphSet(location={"wght": weight})


#: Letter shapes used by the figure being drawn: (font, weight, glyph) -> (id, path).
_shapes: dict[tuple[str, int, str], tuple[str, str]] = {}


def _shape(font: str, weight: int, glyph: str) -> str | None:
    """The id of a letter's shape, or None for a space."""
    key = (font, weight, glyph)
    if key not in _shapes:
        glyphs = _glyphs(font, weight)
        pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
        glyphs[glyph].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        _shapes[key] = (f"g{len(_shapes)}", pen.getCommands())
    ref, path = _shapes[key]
    return ref if path else None


def text(x, y, words, size, fill=INK, font="inter", weight=400, anchor="start", spacing=0.0) -> str:
    """One line of text. Each letter's shape is written once per file and placed by
    reference. A character the font lacks is an error."""
    glyphs, cmap = _glyphs(font, weight), _font(font).getBestCmap()
    scale = size / _font(font)["head"].unitsPerEm
    names = [cmap[ord(c)] for c in words]
    width = sum(glyphs[n].width * scale + spacing for n in names) - spacing
    at = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    placed = []
    for n in names:
        if (ref := _shape(font, weight, n)) is not None:
            placed.append(f'<use href="#{ref}" x="{(at - x) / scale:.0f}"/>')
        at += glyphs[n].width * scale + spacing
    return f'<g fill="{fill}" transform="translate({x} {y}) scale({scale:.6f})">{"".join(placed)}</g>'


def box(x, y, w, h, fill=PANEL, stroke=RULE, r=10, width=1.0) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def line(d, stroke=RULE, width=1.5, cls="") -> str:
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}/>'


def arrow(x, y, fill=HOT, way=1) -> str:
    return f'<path d="M{x} {y}l{-9 * way}-5v10z" fill="{fill}"/>'


def dot(x, y, r, fill, stroke="none") -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'


def mark(x, y, scale) -> str:
    return f'<g transform="translate({x} {y}) scale({scale})">' + "".join(f'<path fill="{c}" d="{d}"/>' for c, d in MARK) + "</g>"


def save(name, w, h, title, body) -> None:
    letters = "".join(f'<path id="{i}" d="{d}"/>' for i, d in _shapes.values() if d)
    _shapes.clear()
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><style>{STYLE}</style><defs>{letters}</defs>{''.join(body)}</svg>\n"
    )
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name}: {len(svg) // 1024} KB")


def banner() -> None:
    w, h = 1280, 400
    out = [box(0.5, 0.5, w - 1, h - 1, PAPER, RULE, 16)]
    # The knowledge graph's own columns, with a request crossing them.
    columns = [
        ("ENTRY", 772, (96, 168, 240)),
        ("CORE", 908, (78, 142, 206, 270)),
        ("HELPERS", 1044, (110, 186, 254)),
        ("DATA", 1180, (142, 222)),
    ]
    links = [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 2), (0, 2, 3), (0, 2, 2), (1, 0, 0), (1, 1, 0), (1, 1, 1),
             (1, 2, 1), (1, 2, 2), (1, 3, 2), (2, 0, 0), (2, 1, 0), (2, 1, 1), (2, 2, 1)]
    request = {(0, 1, 1), (1, 1, 1), (2, 1, 1)}

    def curve(c, a, b):
        x1, y1, x2, y2 = columns[c][1], columns[c][2][a], columns[c + 1][1], columns[c + 1][2][b]
        return f"C{x1 + 60} {y1} {x2 - 60} {y2} {x2} {y2}", f"M{x1} {y1}"

    for link in links:
        if link not in request:
            c, m = curve(*link)
            out.append(line(m + c, "#2f2f37", 1.3))
    path = curve(0, 1, 1)[1] + "".join(curve(*k)[0] for k in sorted(request))
    out += [line(path, HOT_EDGE, 2), line(path, HOT, 3, "pulse")]
    lit = {(0, 1), (1, 1), (2, 1), (3, 1)}
    for c, (label, x, ys) in enumerate(columns):
        for i, y in enumerate(ys):
            hot = (c, i) in lit
            out.append(dot(x, y, 9 if hot else 7, HOT_WASH if hot else SUNK, HOT if hot else "#4a4a55"))
        out.append(text(x, 322, label, 11, DIM, "jetbrains-mono", 500, "middle", 1.4))
    out += [
        mark(58, 98, 1.0),
        text(212, 192, "codelith", 92, INK, "geist", 700, spacing=-3),
        text(216, 240, "Read a codebase once. Use it many times.", 23, MID),
        box(216, 272, 356, 46, SUNK, RULE, 8),
        text(234, 301, "$", 16, HOT_INK, "jetbrains-mono", 600),
        text(254, 301, "codelith analyse ./repo", 16, INK, "jetbrains-mono"),
        f'<rect class="caret" x="482" y="286" width="9" height="19" fill="{HOT}"/>',
    ]
    save("codelith-banner.svg", w, h, "Codelith: read a codebase once, use it many times", out)


SOURCES = [("Git repository", "public or private, any branch"), ("Folder", "read where it sits"), ("Archive", "zip or tarball")]
STAGES = [
    ("Read the files", ""), ("Extract the facts", ""), ("Build the code graph", ""), ("Embed for search", "embedding"),
    ("Summarise the modules", "fast"), ("Name the architecture", "quality"), ("Write the narratives", "quality"),
    ("Plan the documentation", "quality"), ("Suggest questions", "fast"), ("Seal the reading", ""),
]
HOLDS = [
    ("Files", "whole, each content stored once"), ("Facts", "routes, settings, datastores, commands"),
    ("Code graph", "imports, calls, symbols"), ("Chunks and vectors", "search by name and by meaning"),
    ("Modules and narratives", "what each part is for"), ("Architecture", "the parts, and how they connect"),
    ("History", "commits, and how often files change"),
]
APPS = [
    ("Documentation", "written page by page from the reading"), ("Ask the code", "answers with checked citations"),
    ("What changed", "two readings, line by line"), ("Tour", "a guided walk for someone new"),
    ("QA", "findings on exact lines, with fixes"),
]
ALSO = [("Before you edit", "what a change would reach"), ("Review a change", "whether it fits, before you merge"),
        ("MCP server", "12 tools for your coding agent")]


def architecture() -> None:
    w, h = 1600, 880
    top, bottom = 118, 768
    out = [box(0.5, 0.5, w - 1, h - 1, PAPER, RULE, 16),
           text(40, 60, "One reading, many uses", 30, INK, "geist", 650, spacing=-0.5),
           text(1560, 58, "Analysis runs once per commit. Everything on the right reads the result.", 17, MID, anchor="end")]

    def column(x, width, n, title, hot=False):
        out.append(box(x, top, width, bottom - top, PANEL, HOT_EDGE if hot else RULE, 14, 1.5 if hot else 1))
        out.append(text(x + 22, top + 37, n, 14, HOT_INK, "jetbrains-mono", 600))
        out.append(text(x + 52, top + 38, title, 20, INK, "geist", 600))

    def item(x, y, width, height, name, note, fill=SUNK, stroke=RULE):
        out.append(box(x, y, width, height, fill, stroke, 8))
        out.append(text(x + 16, y + height / 2 - 4, name, 16, INK, weight=600))
        out.append(text(x + 16, y + height / 2 + 17, note, 13.5, MID))

    column(40, 290, "1", "Sources")
    for i, (name, note) in enumerate(SOURCES):
        item(58, 297 + i * 104, 254, 84, name, note)

    column(390, 330, "2", "Analysis")
    for i, (name, tier) in enumerate(STAGES):
        y = 178 + i * 57
        if i:
            out.append(line(f"M424 {y - 13}V{y + 9}", "#34343c"))
        out.append(dot(424, y + 22, 13, SUNK, "#3a3a43"))
        out.append(text(424, y + 26.5, str(i + 1), 12, MID, "jetbrains-mono", 500, "middle"))
        out.append(text(450, y + 27.5, name, 16, INK, weight=500))
        if tier:
            out.append(text(702, y + 27, tier, 12, DIM, "jetbrains-mono", 400, "end"))

    column(780, 370, "3", "Knowledge base", hot=True)
    for i, (name, note) in enumerate(HOLDS):
        item(798, 178 + i * 73, 334, 63, name, note, HOT_WASH, HOT_EDGE)
    out.append(text(965, 725, "One SQLite file on your machine", 14, MID, anchor="middle"))
    out.append(text(965, 746, "One reading per commit", 14, MID, anchor="middle"))

    column(1210, 350, "4", "What reads it")
    for i, (name, note) in enumerate(APPS):
        item(1228, 178 + i * 67, 314, 58, name, note)
    out.append(text(1228, 538, "ON THE SAME BASE", 11.5, DIM, "jetbrains-mono", 500, spacing=1.2))
    for i, (name, note) in enumerate(ALSO):
        item(1228, 552 + i * 67, 314, 58, name, note)

    for a, b in ((330, 390), (720, 780), (1150, 1210)):
        out += [line(f"M{a + 6} 443H{b - 14}", HOT, 2, "flow"), arrow(b - 5, 443)]
    # The way back: what a new commit gets to keep.
    out += [line("M965 768V812H555V782", HOT_EDGE, 2, "flow"), f'<path d="M555 773l-5 9h10z" fill="{HOT}"/>',
            text(760, 842, "A new commit keeps what did not change", 15, MID, anchor="middle"),
            text(40, 842, "fast, quality, embedding: the model tier a stage uses", 13.5, DIM),
            text(1560, 842, "Models run wherever you point them", 13.5, DIM, anchor="end")]
    save("architecture.svg", w, h, "Sources are analysed once per commit into a knowledge base, read by five apps, two checks and an MCP server", out)


if __name__ == "__main__":
    banner()
    architecture()
