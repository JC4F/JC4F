"""Generate assets/cosine-hero.svg: an animated cosine-similarity card for the GitHub profile README.

    python3 tools/gen_hero.py            # animated SVG (SMIL), what the README uses
    python3 tools/gen_hero.py --frame 9  # static frame k (0..71) to preview, written to /tmp/hero-frame.svg

A query vector q sweeps around a fixed document vector d. The green bar is q projected onto d, and the
meter on the right shows cos(theta) from -1 to +1: the score vector search uses to rank documents.
SMIL animations work when GitHub renders the SVG through <img>; no script, no external assets.
"""

import math
import sys
from pathlib import Path

W, H = 880, 300
O = (170.0, 150.0)          # origin of the plot
R = 105.0                   # vector length
PHI = 20.0                  # angle of d, degrees
N = 72                      # keyframes (5 degrees each)
DUR = "14s"
WEDGE_R = 34.0
METER_X0, METER_X1, METER_Y = 380.0, 780.0, 196.0
METER_MID = (METER_X0 + METER_X1) / 2
METER_HALF = (METER_X1 - METER_X0) / 2

BG, BORDER, GRID = "#0d1117", "#30363d", "#21262d"
TEXT, MUTED = "#e6edf3", "#8b949e"
BLUE, ORANGE, GREEN = "#58a6ff", "#f0883e", "#3fb950"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def pt(angle_deg: float, r: float = R) -> tuple[float, float]:
    a = math.radians(angle_deg)
    return O[0] + r * math.cos(a), O[1] - r * math.sin(a)


def wrap(deg: float) -> float:
    """Wrap to (-180, 180]."""
    d = (deg + 180.0) % 360.0 - 180.0
    return 180.0 if d == -180.0 else d


def frame(k: int, delta_override: float | None = None) -> dict:
    t = 360.0 * k / N
    delta = wrap(t - PHI) if delta_override is None else delta_override
    c = math.cos(math.radians(delta))
    qx, qy = pt(t)
    dx, dy = math.cos(math.radians(PHI)), -math.sin(math.radians(PHI))
    px, py = O[0] + R * c * dx, O[1] + R * c * dy
    arc = [pt(PHI + delta * i / 14, WEDGE_R) for i in range(15)]
    wedge = " ".join(f"{x:.1f},{y:.1f}" for x, y in [O] + arc)
    lx, ly = pt(PHI + delta / 2, WEDGE_R + 14)
    bar_x = METER_MID if c >= 0 else METER_MID + METER_HALF * c
    return dict(qx=qx, qy=qy, px=px, py=py, wedge=wedge, lx=lx, ly=ly, bar_x=bar_x, bar_w=METER_HALF * abs(c),
                tx=qx + 12 * math.cos(math.radians(t)), ty=qy - 12 * math.sin(math.radians(t)) + 4)


def timeline():
    """(keyTime, frame) pairs; the theta wedge flips sides at 180 degrees, so that instant appears twice."""
    out = []
    for k in range(N + 1):
        kt = k / N
        f = frame(k % N if k < N else 0)
        if k == N:
            f = frame(0)
        out.append((kt, f, None))
        if abs(abs(wrap(360.0 * k / N - PHI)) - 180.0) < 1e-9:
            out.append((kt, frame(k, -180.0), "flip"))
    return out


def anim(attr: str, key: str, steps, fmt="{:.1f}") -> str:
    vals = ";".join(fmt.format(f[key]) if not isinstance(f[key], str) else f[key] for _, f, _ in steps)
    times = ";".join(f"{kt:.4f}" for kt, _, _ in steps)
    return (f'<animate attributeName="{attr}" dur="{DUR}" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{times}" values="{vals}"/>')


def build(static_k: int | None = None) -> str:
    steps = timeline()
    smooth = [s for s in steps if s[2] is None]       # continuous quantities ignore the flip duplicate
    f0 = frame(static_k if static_k is not None else 0)
    A = (lambda attr, key, st=smooth: anim(attr, key, st)) if static_k is None else (lambda *a, **k: "")
    dx_, dy_ = pt(PHI)
    grid = "".join(
        f'<line x1="{O[0] + i * 35:.0f}" y1="30" x2="{O[0] + i * 35:.0f}" y2="270" stroke="{GRID}"/>' for i in range(-4, 5)
    ) + "".join(
        f'<line x1="30" y1="{O[1] + j * 35:.0f}" x2="310" y2="{O[1] + j * 35:.0f}" stroke="{GRID}"/>' for j in range(-3, 4)
    )
    ticks = "".join(
        f'<line x1="{x:.0f}" y1="{METER_Y - 7}" x2="{x:.0f}" y2="{METER_Y + 7}" stroke="{MUTED}"/>'
        f'<text x="{x:.0f}" y="{METER_Y + 24}" fill="{MUTED}" font-size="12" text-anchor="middle" font-family="{MONO}">{lab}</text>'
        for x, lab in ((METER_X0, "-1"), (METER_MID, "0"), (METER_X1, "+1"))
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
  aria-label="Animated cosine similarity: a query vector q circles a document vector d; its projection onto d and a meter show cos theta from -1 to +1, the score vector search uses to rank documents.">
  <title>cos θ: the score behind vector search</title>
  <defs>
    <marker id="hq" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>
    <marker id="hd" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>
  </defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG}" stroke="{BORDER}"/>
  {grid}
  <line x1="30" y1="{O[1]}" x2="310" y2="{O[1]}" stroke="{BORDER}"/>
  <line x1="{O[0]}" y1="30" x2="{O[0]}" y2="270" stroke="{BORDER}"/>
  <circle cx="{O[0]}" cy="{O[1]}" r="{R}" fill="none" stroke="{BORDER}" stroke-dasharray="3 5"/>

  <polygon points="{f0['wedge']}" fill="{BLUE}" fill-opacity="0.16">{"" if static_k is not None else anim("points", "wedge", steps)}</polygon>
  <line x1="{f0['qx']:.1f}" y1="{f0['qy']:.1f}" x2="{f0['px']:.1f}" y2="{f0['py']:.1f}" stroke="{MUTED}" stroke-dasharray="4 4">
    {A("x1", "qx")}{A("y1", "qy")}{A("x2", "px")}{A("y2", "py")}
  </line>
  <line x1="{O[0]}" y1="{O[1]}" x2="{dx_:.1f}" y2="{dy_:.1f}" stroke="{ORANGE}" stroke-width="3" marker-end="url(#hd)"/>
  <line x1="{O[0]}" y1="{O[1]}" x2="{f0['px']:.1f}" y2="{f0['py']:.1f}" stroke="{GREEN}" stroke-width="7" stroke-linecap="round" stroke-opacity="0.9">
    {A("x2", "px")}{A("y2", "py")}
  </line>
  <line x1="{O[0]}" y1="{O[1]}" x2="{f0['qx']:.1f}" y2="{f0['qy']:.1f}" stroke="{BLUE}" stroke-width="3" marker-end="url(#hq)">
    {A("x2", "qx")}{A("y2", "qy")}
  </line>
  <text x="{f0['lx']:.1f}" y="{f0['ly'] + 4:.1f}" fill="{TEXT}" font-size="14" text-anchor="middle" font-family="{SANS}" font-style="italic">θ{"" if static_k is not None else anim("x", "lx", steps) + anim("y", "ly", [(kt, dict(f, ly=f["ly"] + 4), tag) for kt, f, tag in steps])}</text>
  <text x="{dx_ + 14:.1f}" y="{dy_ + 2:.1f}" fill="{ORANGE}" font-size="15" font-weight="700" font-family="{SANS}">d</text>
  <text x="{f0['tx']:.1f}" y="{f0['ty']:.1f}" fill="{BLUE}" font-size="15" font-weight="700" font-family="{SANS}" text-anchor="middle">q{A("x", "tx")}{A("y", "ty")}</text>
  <text x="44" y="285" fill="{MUTED}" font-size="11" font-family="{SANS}"><tspan fill="{BLUE}">q</tspan> query · <tspan fill="{ORANGE}">d</tspan> document · <tspan fill="{GREEN}">█</tspan> projection</text>

  <text x="{METER_X0}" y="78" fill="{TEXT}" font-size="30" font-weight="700" font-family="{SANS}">Le Minh Quan</text>
  <text x="{METER_X0}" y="106" fill="{MUTED}" font-size="16" font-family="{SANS}">Software Engineer · Applied AI · Hanoi</text>
  <text x="{METER_X0}" y="150" fill="{TEXT}" font-size="16" font-family="{MONO}">cos θ = (q · d) / (‖q‖ ‖d‖)</text>
  <line x1="{METER_X0}" y1="{METER_Y}" x2="{METER_X1}" y2="{METER_Y}" stroke="{BORDER}" stroke-width="10" stroke-linecap="round"/>
  <rect x="{f0['bar_x']:.1f}" y="{METER_Y - 5}" width="{f0['bar_w']:.1f}" height="10" rx="2" fill="{GREEN}">{A("x", "bar_x")}{A("width", "bar_w")}</rect>
  {ticks}
  <text x="{METER_X0}" y="252" fill="{MUTED}" font-size="13" font-family="{SANS}">The score vector search uses to rank documents in a RAG system.</text>
  <text x="{METER_X0}" y="274" fill="{MUTED}" font-size="13" font-family="{SANS}">Learning AI from first principles · math-to-ml.vercel.app</text>
</svg>
'''


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    if "--frame" in sys.argv:
        k = int(sys.argv[sys.argv.index("--frame") + 1]) % N
        Path("/tmp/hero-frame.svg").write_text(build(static_k=k), encoding="utf-8")
        print("wrote /tmp/hero-frame.svg (frame", k, ")")
    else:
        out = root / "assets" / "cosine-hero.svg"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build(), encoding="utf-8")
        print("wrote", out, f"({out.stat().st_size} bytes)")
