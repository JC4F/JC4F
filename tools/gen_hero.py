"""Generate assets/hero-*.svg: the eval-gate picture at the top of the GitHub profile README.

    python3 tools/gen_hero.py            # the four animated SVGs the README uses
    python3 tools/gen_hero.py --frame 5  # still picture of beat k (0..5), written to the temp folder

Forty hairlines run into an evaluation gate and only the correct answers keep their color.
There is one file per theme (dark, light) and layout (wide, phone), with a transparent background.
SMIL animations work when GitHub renders the SVG through <img>; no script, no external assets.
"""

import math
import sys
import tempfile
from html import escape
from pathlib import Path

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# GitHub's own text colors, so the picture sits on the page with no box around it.
THEMES = {
    "dark": dict(fg="#e6edf3", muted="#9198a1", faint="#6e7681", accent="#3fb950"),
    "light": dict(fg="#1f2328", muted="#59636e", faint="#818b98", accent="#1a7f37"),
}

# (answer, how many of the 1,000, hairlines drawn for it, the comment under the gate)
# The last row is the only one that passes.
ANSWERS = [
    ('"You\'re absolutely right!"', 312, 12, "the user was not right"),
    ("cites a paper from 2031", 241, 10, "the DOI resolves to a bakery"),
    ("9.11 is bigger than 9.9", 198, 8, "explained in four confident steps"),
    ("glue goes on pizza", 143, 6, "source: one forum post"),
    ("as a language model, I...", 52, 2, "and then it did it anyway"),
    ("correct", 54, 2, "shipped. nobody noticed."),
]
BEAT = 4                          # seconds each answer stays lit
LOOP = BEAT * len(ANSWERS)

LABEL = ("Le Minh Quan, software engineer. A thousand confident answers run into an evaluation gate; "
         "one thin colored line gets through.")

# A viewer who asks for reduced motion gets the still group. SMIL ignores that setting on its own.
STYLE = (".still{display:none}"
         "@media (prefers-reduced-motion:reduce){.live{display:none}.still{display:inline}}")


def num(v: float) -> str:
    v = math.floor(v * 10 + 0.5) / 10
    return str(int(v)) if v == int(v) else str(v)


def text(x, y, size, fill, content, extra="", inner="") -> str:
    return f'<text x="{num(x)}" y="{num(y)}" font-size="{size}" fill="{fill}" {extra}>{escape(content, False)}{inner}</text>'


def mono(x, y, size, fill, content, extra="", inner="") -> str:
    return text(x, y, size, fill, content, f'font-family="{MONO}" xml:space="preserve" {extra}', inner)


def lit(attr: str, row: int, off, on, early: float = 0, fade: float = 0.4) -> str:
    """Loop `attr` so that it holds `on` during the row's beat and `off` the rest of the time.

    `early` ends the beat that many seconds sooner, so one comment is gone before the next one fades in.
    """
    start, end = row * BEAT, (row + 1) * BEAT - early
    keys = [(0, off), (start, off), (start + fade, on)] if start else [(0, on)]
    if end < LOOP:
        keys += [(end, on), (end + fade, off), (LOOP, off)]
    else:
        keys += [(LOOP - fade, on), (LOOP, off)]
    values = ";".join(str(v) for _, v in keys)
    times = ";".join(f"{t / LOOP:.4f}".rstrip("0").rstrip(".") for t, _ in keys)
    return (f'<animate attributeName="{attr}" values="{values}" keyTimes="{times}" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>')


def scene(c: dict, phone: bool, beat: int | None) -> str:
    """Everything under the name. `beat` None animates; a row number draws that moment as a still."""
    live = beat is None
    y0, spacing = (150, 5.4) if phone else (122, 3.9)
    x_gate, x_end, x_text = (150, 222, 234) if phone else (400, 548, 566)
    row_h, y_rows = (43, 142) if phone else (29, 112)
    lines = sum(row[2] for row in ANSWERS)

    out = mono(4, y0 - (30 if phone else 16), 14, c["muted"], "1,000 confident AI answers, numbers made up")
    index = 0
    for j, (answer, count, strands, comment) in enumerate(ANSWERS):
        ok = j == len(ANSWERS) - 1
        y_row = y_rows + j * row_h + (4 if phone else 9)
        for q in range(strands):
            y = y0 + index * spacing
            y_end = y_row + (q - (strands - 1) / 2) * (1.9 if phone else 1.35)
            bend = (x_end - x_gate) * 0.55
            path = (f"M4 {num(y)}H{x_gate - 30}"
                    f"C{num(x_gate + bend * 0.5)} {num(y)} {num(x_end - bend)} {num(y_end)} {x_end} {num(y_end)}")
            opacity = 1 if ok or j == beat else 0.45
            glow = lit("opacity", j, 0.45, 1) if live and not ok else ""
            out += (f'<path d="{path}" fill="none" stroke="{c["accent"] if ok else c["faint"]}" '
                    f'stroke-width="{1.8 if ok else 1}" opacity="{opacity}">{glow}</path>')
            if live:
                # The negative begin spreads the dots along their paths from the first frame.
                out += (f'<circle r="{3 if ok else 1.9}" fill="{c["accent"] if ok else c["muted"]}">'
                        f'<animateMotion dur="{num(5 + (index * 7 % 5) * 0.7)}s" begin="-{num(index * 1.7 % 5)}s" '
                        f'repeatCount="indefinite" path="{path}"/></circle>')
            index += 1

        def highlighted(rest: str) -> tuple[str, str]:
            if ok:
                return c["accent"], ""
            if live:
                return rest, lit("fill", j, rest, c["fg"])
            return (c["fg"] if j == beat else rest), ""

        fill, glow = highlighted(c["muted"])
        out += "<g>" + mono(x_text, y_row + 5, 13 if phone else 15.5, fill, answer,
                            'font-weight="600"' if ok else "", glow)
        if phone:
            out += mono(x_text, y_row + 21, 13, c["accent"] if ok else c["faint"], str(count))
        else:
            fill, glow = highlighted(c["faint"])
            out += mono(876, y_row + 5, 15.5, fill, str(count), 'text-anchor="end"', glow)
        out += "</g>"

        verdict_y = 438 if phone else 304
        shown = j == (0 if live else beat)
        out += (f'<g opacity="{1 if shown else 0}">{lit("opacity", j, 0, 1, early=0.5) if live else ""}'
                + mono(4, verdict_y, 14, c["accent"] if ok else c["muted"], "pass     " if ok else "blocked  ")
                + mono(80, verdict_y, 14, c["faint"], "// " + comment) + "</g>")

    bottom = y0 + lines * spacing
    out += f'<path d="M{x_gate} {num(y0 - (6 if phone else 26))}V{num(bottom + 6)}" stroke="{c["fg"]}" stroke-width="1.5"/>'
    question = "eval: is it true?"
    if phone:
        out += mono(x_gate - 4, bottom + 24, 13, c["fg"], question, 'text-anchor="middle"')
    else:
        out += mono(x_gate + 8, y0 - 16, 13, c["fg"], question)
    return out


def build(theme: str, phone: bool, beat: int | None = None) -> str:
    c = THEMES[theme]
    w, h = (480, 470) if phone else (880, 316)
    name = (text(4, 38, 32 if phone else 34, c["fg"], "Le Minh Quan", 'font-weight="600" letter-spacing="-.6"')
            + text(5, 63, 15.5, c["muted"], "Software Engineer · Hanoi"))
    if beat is None:
        body = (f'<style>{STYLE}</style>{name}<g class="live">{scene(c, phone, None)}</g>'
                f'<g class="still">{scene(c, phone, len(ANSWERS) - 1)}</g>')
    else:
        body = name + scene(c, phone, beat)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{LABEL}" font-family="{SANS}"><title>{LABEL}</title>{body}</svg>\n')


if __name__ == "__main__":
    if "--frame" in sys.argv:
        k = int(sys.argv[sys.argv.index("--frame") + 1]) % len(ANSWERS)
        out = Path(tempfile.gettempdir()) / "hero-frame.svg"
        out.write_text(build("dark", False, beat=k), encoding="utf-8")
        print("wrote", out, "(beat", k, ")")
    else:
        assets = Path(__file__).resolve().parent.parent / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        for theme in THEMES:
            for phone in (False, True):
                out = assets / f"hero-{theme}{'-phone' if phone else ''}.svg"
                out.write_text(build(theme, phone), encoding="utf-8")
                print("wrote", out, f"({out.stat().st_size} bytes)")
