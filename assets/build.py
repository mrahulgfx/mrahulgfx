"""Draws the profile README images: a name in a contribution graph, and project cards.

Edit the text below, then run: python3 assets/build.py
Pass a folder to also write 1280x640 social preview cards there.
"""
import base64
import re
import sys
import xml.dom.minidom
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "src"
TEAL, PEARL, LIME, SOFT = "#0b3048", "#f2f0e9", "#b9f12f", "#c8d3d6"
LEVELS = ["#b9f12f", "#a5dc1c", "#cdf768"]
MIME = {".webp": "image/webp", ".png": "image/png", ".woff2": "font/woff2"}

STATUS = "Open to full stack and frontend roles"
TAGLINE = "Full stack developer, from database to browser."
STACK = "React, Next.js, TypeScript, Node.js, PostgreSQL"
# file, name, subtitle, crop of the screenshot (x, y, width, height), full image size, repo for the social card
FULL = (0, 0, 1600, 1000)
PROJECTS = [
    ("supportiq.webp", "SupportIQ", "AI customer support platform", FULL, (1600, 1000), "SupportIQ"),
    ("hourweft.webp", "Hourweft", "Work log and timesheets", FULL, (1600, 1000), "Hourweft"),
    ("lumina.webp", "Lumina", "AI chat assistant", FULL, (1600, 1000), "Lumina"),
    ("cinepulse.webp", "CinePulse", "Movie watchlists", FULL, (1600, 1000), None),
    ("runlet.png", "Runlet", "Win+R launcher in Rust", (72, 71, 772, 646), (915, 788), "runlet"),
    ("agent-radar.png", "Agent Radar", "Live status for AI agents", (34, 34, 338, 327), (407, 482), "agent-radar"),
]
# Seven rows per letter, one per weekday.
LETTERS = {
    "R": "1110 1001 1001 1110 1010 1001 1001", "A": "0110 1001 1001 1111 1001 1001 1001",
    "H": "1001 1001 1001 1111 1001 1001 1001", "U": "1001 1001 1001 1001 1001 1001 0110",
    "L": "100 100 100 100 100 100 111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "I": "1 1 1 1 1 1 1", "S": "0111 1000 1000 0110 0001 0001 1110",
    "Y": "10001 10001 01010 00100 00100 00100 00100", " ": "0 0 0 0 0 0 0",
}


def data(name):
    path = SRC / name
    return f"data:{MIME[path.suffix]};base64,{base64.b64encode(path.read_bytes()).decode()}"


FONTS = {"g": ("grotesk", 700), "m": ("grotesk-md", 500), "i": ("inter", 600)}
TOPO = re.search(r"<g.*</g>", (SRC / "topo-lime.svg").read_text(), re.S).group()


def text(x, y, size, cls, fill, body, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" fill="{fill}" {extra}>{escape(body)}</text>'


def svg(name, w, h, label, body, css="", panel=True, out=HERE, radius=36):
    for cls, (font, weight) in FONTS.items():
        if f'class="{cls}"' in body:
            css += (f'@font-face{{font-family:{cls};src:url({data(font + ".woff2")}) format("woff2")}}'
                    f".{cls}{{font-family:{cls},Helvetica,Arial,sans-serif;font-weight:{weight}}}")
    ground = (
        f'<clipPath id="p"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath><g clip-path="url(#p)">'
        f'<rect width="{w}" height="{h}" fill="{TEAL}"/>'
        f'<svg width="{w}" height="{h}" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" opacity=".13">{TOPO}</svg>'
        if panel else "<g>"
    )
    edge = f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{max(radius - 1.5, 0)}" fill="none" stroke="{TEAL}" stroke-width="3"/>' if panel else ""
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
        f"<style>{css}</style>{ground}{body}{edge}</g></svg>"
    )
    xml.dom.minidom.parseString(doc)  # a stray & or < would show as a broken image on GitHub
    (out / f"{name}.svg").write_text(doc)


def spell(word):
    """Seven strings of 0s and 1s, with one empty column between letters."""
    return ["0".join(rows) for rows in zip(*(LETTERS[c].split() for c in word))]


# Starts dim, not hidden: the name stays readable if a viewer freezes the first frame.
GRID_CSS = (
    ".c{animation:c .45s cubic-bezier(.2,.8,.2,1) backwards}@keyframes c{from{opacity:.4}}"
    "@media(prefers-reduced-motion:reduce){.c{animation:none}}"
)


def graph(rows, x, y, pitch, cols):
    """A contribution graph `cols` weeks wide with the word centred in it."""
    pad = (cols - len(rows[0])) // 2
    rows = [("0" * pad + row).ljust(cols, "0") for row in rows]
    cell = pitch * .8
    square = f'width="{cell:.1f}" height="{cell:.1f}" rx="{cell * .24:.1f}"'
    empty = lit = ""
    for c in range(cols):
        column = ""
        for r, row in enumerate(rows):
            at = f'x="{x + c * pitch:.1f}" y="{y + r * pitch:.1f}" {square}'
            empty += f"<rect {at}/>"
            if row[c] == "1":
                column += f'<rect {at} fill="{LEVELS[(c * 5 + r * 3) % 7 % 3]}"/>'
        if column:
            lit += f'<g class="c" style="animation-delay:{c * .03:.2f}s">{column}</g>'
    return f'<g fill="{PEARL}" fill-opacity=".08">{empty}</g>{lit}'


def hero():
    label = f"Rahul Mishra. {TAGLINE} {STACK}."
    name = spell("RAHUL MISHRA")
    assert len(name[0]) == 53, "the name should fill a year of weeks"
    pitch = 1152 / 53
    svg("hero", 1280, 470, label, (
        graph(name, 66, 72, pitch, 53)
        + text(64, 318, 46, "m", PEARL, TAGLINE, 'letter-spacing="-.02em"')
        + text(64, 366, 25, "i", SOFT, STACK)
        + f'<rect x="66" y="406" width="17" height="17" rx="4" fill="{LIME}"/>' + text(96, 422, 22, "i", LIME, STATUS)
    ), GRID_CSS)

    pitch = 632 / 27
    svg("hero-phone", 720, 660, label, (
        graph(spell("RAHUL"), 46, 52, pitch, 27) + graph(spell("MISHRA"), 46, 52 + 8 * pitch, pitch, 27)
        + text(44, 482, 46, "m", PEARL, "Full stack developer,", 'letter-spacing="-.02em"') + text(44, 536, 46, "m", PEARL, "from database to browser.", 'letter-spacing="-.02em"')
        + f'<rect x="46" y="580" width="24" height="24" rx="6" fill="{LIME}"/>' + text(84, 602, 30, "i", LIME, STATUS)
    ), GRID_CSS)


def project(i, file, title, subtitle, crop, size, repo, social=False):
    """The screenshot fills one side and breaks into graph squares where it meets the text."""
    h, cell, loose = (640, 40, 3) if social else (380, 38, 3)
    solid = 520 if social else 476
    flip = crop is not FULL or (i % 2 and not social)  # app windows need their left edge showing
    width = solid + loose * cell
    x = 0 if flip else 1280 - width
    mask = f'<rect x="{0 if flip else 1280 - solid}" width="{solid}" height="{h}"/>'
    for c in range(loose):
        for r in range(h // cell):
            if (r * 7 + c * 5 + i * 3) % 11 < [8, 5, 2][c]:  # fewer squares further from the picture
                sx = solid + c * cell if flip else 1280 - solid - (c + 1) * cell
                mask += f'<rect x="{sx + 3}" y="{r * cell + 3}" width="{cell - 6}" height="{cell - 6}" rx="8"/>'
    left, top = (width + 52 if flip else 64), (300 if social else 196)
    body = (
        f'<clipPath id="s">{mask}</clipPath><g clip-path="url(#s)">'
        f'<svg x="{x}" width="{width}" height="{h}" viewBox="{crop[0]} {crop[1]} {crop[2]} {crop[3]}" preserveAspectRatio="xMinYMin slice">'
        f'<image href="{data(file)}" width="{size[0]}" height="{size[1]}"/></svg></g>'
        + text(left - 4, top, 98, "g", PEARL, title, 'letter-spacing="-.045em"')
        + text(left, top + 62, 36, "m", LIME, subtitle, 'letter-spacing="-.01em"')
    )
    if social:
        body += text(left, 574, 25, "i", SOFT, f"github.com/mrahulgfx/{repo}")
    svg(Path(file).stem, 1280, h, f"{title}: {subtitle}", body, out=Path(sys.argv[1]) if social else HERE, radius=0 if social else 36)


def button(slug, label, w, primary=False):
    fill, ink = (LIME, TEAL) if primary else (TEAL, PEARL)
    svg(slug, w, 52, label, f'<rect width="{w}" height="52" rx="13" fill="{fill}"/>' + text(w / 2, 33, 19, "i", ink, label, 'text-anchor="middle"'), panel=False)


if __name__ == "__main__":
    hero()
    svg("say-hi", 1280, 296, "Say hi: mrahuls104@gmail.com", graph(spell("SAY HI"), 66, 72, 1152 / 53, 53), GRID_CSS)
    button("btn-portfolio", "Portfolio", 134, primary=True)
    button("btn-resume", "Résumé", 124)
    button("btn-linkedin", "LinkedIn", 128)
    button("btn-email", "Email", 104)
    for i, row in enumerate(PROJECTS):
        project(i, *row)
        if len(sys.argv) > 1 and row[-1]:
            project(i, *row, social=True)
