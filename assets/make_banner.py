"""Generates the profile banner: a wireframe height field in perspective, light and dark variants.

    python assets/make_banner.py
"""
import math
from pathlib import Path

W, H = 1200, 320
HORIZON = 118          # screen y of the horizon
FOV = 260.0            # focal length in px
CAM_H = 1.9            # camera height above the ground plane
ROWS, COLS = 34, 110   # mesh resolution (depth x width)
Z_NEAR, Z_FAR = 1.6, 16.0
X_SPAN = 26.0          # world width of the mesh


def height(x: float, z: float) -> float:
    """A valley: two ridges with a few soft sine octaves on top."""
    ridge = 1.35 * math.exp(-((x - 6.5) ** 2) / 18) + 1.1 * math.exp(-((x + 7.5) ** 2) / 26)
    hills = 0.32 * math.sin(0.55 * x + 0.9 * z) + 0.18 * math.sin(1.3 * x - 0.4 * z + 1.7)
    hills += 0.08 * math.sin(2.9 * x + 1.9 * z)
    return ridge + hills * (0.6 + 0.4 * math.sin(0.25 * z))


def project(x: float, y: float, z: float) -> tuple[float, float]:
    return W * 0.64 + x / z * FOV, HORIZON + (CAM_H - y) / z * FOV


def mesh_paths() -> list[tuple[str, float]]:
    """Polylines along x for each depth row; opacity fades with distance."""
    out = []
    for i in range(ROWS):
        t = i / (ROWS - 1)
        z = Z_NEAR + (Z_FAR - Z_NEAR) * t ** 1.6
        pts = []
        for j in range(COLS):
            x = -X_SPAN / 2 + X_SPAN * j / (COLS - 1)
            sx, sy = project(x, height(x, z), z)
            pts.append(f"{sx:.1f},{sy:.1f}")
        out.append(("M" + " L".join(pts), 0.95 - 0.8 * t))
    # a few lines across depth to make it read as a mesh
    for j in range(0, COLS, 6):
        x = -X_SPAN / 2 + X_SPAN * j / (COLS - 1)
        pts = []
        for i in range(ROWS):
            z = Z_NEAR + (Z_FAR - Z_NEAR) * (i / (ROWS - 1)) ** 1.6
            sx, sy = project(x, height(x, z), z)
            pts.append(f"{sx:.1f},{sy:.1f}")
        out.append(("M" + " L".join(pts), 0.35))
    return out


THEMES = {
    "light": dict(fg="#1f2328", muted="#59636e", a="#0f766e", b="#4f46e5", stars="#8c959f"),
    "dark":  dict(fg="#e6edf3", muted="#9198a1", a="#2dd4bf", b="#818cf8", stars="#6e7681"),
}

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"


def svg(theme: str) -> str:
    c = THEMES[theme]
    sw = 1.15 if theme == "light" else 1.0
    lines = "\n".join(
        f'    <path d="{d}" stroke-opacity="{o:.2f}"/>' for d, o in mesh_paths()
    )
    # deterministic "stars" above the horizon
    stars = []
    for k in range(46):
        sx = (k * 263.7) % (W * 0.62) + W * 0.38
        sy = (k * 97.3) % (HORIZON - 30) + 12
        stars.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{0.6 + (k % 3) * 0.35:.2f}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Soundarya Goski: Visual Computing, TU Wien">
  <defs>
    <linearGradient id="stroke" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="{c['a']}"/>
      <stop offset="1" stop-color="{c['b']}"/>
    </linearGradient>
    <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0.30" stop-color="#fff" stop-opacity="0"/>
      <stop offset="0.55" stop-color="#fff" stop-opacity="1"/>
      <stop offset="0.93" stop-color="#fff" stop-opacity="1"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="vfade" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0.70" stop-color="#fff" stop-opacity="1"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
    <mask id="mv"><rect width="{W}" height="{H}" fill="url(#vfade)"/></mask>
  </defs>
  <g mask="url(#mv)"><g mask="url(#m)">
    <g fill="{c['stars']}" opacity="0.7">{''.join(stars)}</g>
    <g fill="none" stroke="url(#stroke)" stroke-width="{sw}" stroke-linejoin="round">
{lines}
    </g>
  </g></g>
  <g font-family="{MONO}">
    <text x="56" y="132" font-family="{SANS}" font-size="46" font-weight="600" fill="{c['fg']}" letter-spacing="-0.5">Soundarya Goski</text>
    <text x="58" y="172" font-size="17" fill="{c['muted']}">M.Sc. Visual Computing · TU Wien</text>
    <text x="58" y="222" font-size="15" fill="{c['a']}">data pipelines · monitoring · graphics</text>
  </g>
</svg>
"""


if __name__ == "__main__":
    here = Path(__file__).parent
    for t in THEMES:
        (here / f"banner-{t}.svg").write_text(svg(t), encoding="utf-8")
        print("wrote", here / f"banner-{t}.svg")
