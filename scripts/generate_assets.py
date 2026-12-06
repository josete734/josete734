#!/usr/bin/env python3
"""Generate light and dark technical-blueprint SVG assets for github.com/josete734."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', "
    "Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
    "'Liberation Mono', monospace"
)

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "canvas": "#FFFFFF",
        "surface": "#FAFAFA",
        "surface_alt": "#F4F4F5",
        "border": "#E4E4E7",
        "border_strong": "#D4D4D8",
        "grid": "#D4D4D8",
        "grid_opacity": "0.55",
        "ink": "#09090B",
        "ink_2": "#3F3F46",
        "ink_3": "#71717A",
        "ink_4": "#A1A1AA",
        "accent": "#E85002",
        "accent_soft": "#FFF2EB",
        "ok": "#16A34A",
    },
    "dark": {
        "canvas": "#0D1117",
        "surface": "#121821",
        "surface_alt": "#18202B",
        "border": "#262E3A",
        "border_strong": "#3B4657",
        "grid": "#303A4A",
        "grid_opacity": "0.6",
        "ink": "#F4F4F5",
        "ink_2": "#B4BCC8",
        "ink_3": "#7D8694",
        "ink_4": "#525C6B",
        "accent": "#FF621F",
        "accent_soft": "#2A1811",
        "ok": "#22C55E",
    },
}


def render_quadcopter(t: dict[str, str], cx: float, cy: float) -> str:
    """Render an orthogonal top-down quadcopter schematic with counter-rotating props."""
    arm = 47.0
    # Top-down X-frame: FL=CW, FR=CCW, RL=CCW, RR=CW
    rotors = [
        ("FL", cx - arm, cy - arm, "cw"),
        ("FR", cx + arm, cy - arm, "ccw"),
        ("RL", cx - arm, cy + arm, "ccw"),
        ("RR", cx + arm, cy + arm, "cw"),
    ]

    parts: list[str] = []

    # Reference axes (dashed)
    parts.append(
        f'<line x1="{cx:.1f}" y1="{cy - 92:.1f}" x2="{cx:.1f}" y2="{cy + 92:.1f}" '
        f'stroke="{t["ink_4"]}" stroke-width="0.75" stroke-dasharray="2 3" opacity="0.5"/>'
    )
    parts.append(
        f'<line x1="{cx - 96:.1f}" y1="{cy:.1f}" x2="{cx + 96:.1f}" y2="{cy:.1f}" '
        f'stroke="{t["ink_4"]}" stroke-width="0.75" stroke-dasharray="2 3" opacity="0.5"/>'
    )

    # Forward FOV cone (subtle accent lines from front camera)
    cam_y = cy - 22.0
    parts.append(
        f'<path d="M {cx:.1f} {cam_y:.1f} L {cx - 24:.1f} {cam_y - 52:.1f} '
        f'A 57 57 0 0 1 {cx + 24:.1f} {cam_y - 52:.1f} Z" '
        f'fill="{t["accent"]}" fill-opacity="0.08"/>'
    )
    parts.append(
        f'<line x1="{cx:.1f}" y1="{cam_y:.1f}" x2="{cx - 24:.1f}" y2="{cam_y - 52:.1f}" '
        f'stroke="{t["accent"]}" stroke-width="0.9" stroke-dasharray="2 2.5" opacity="0.65"/>'
    )
    parts.append(
        f'<line x1="{cx:.1f}" y1="{cam_y:.1f}" x2="{cx + 24:.1f}" y2="{cam_y - 52:.1f}" '
        f'stroke="{t["accent"]}" stroke-width="0.9" stroke-dasharray="2 2.5" opacity="0.65"/>'
    )
    # Heading marker (FWD triangle)
    parts.append(
        f'<polygon points="{cx:.1f},{cy - 84:.1f} {cx - 3.6:.1f},{cy - 77.5:.1f} '
        f'{cx + 3.6:.1f},{cy - 77.5:.1f}" fill="{t["accent"]}"/>'
    )

    # Structural arms (twin parallel struts for crisp CAD look)
    offset = 2.6
    for _, rx, ry, _ in rotors:
        dx = rx - cx
        dy = ry - cy
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        px, py = -uy * offset, ux * offset
        x1, y1 = cx + ux * 16.0, cy + uy * 16.0
        x2, y2 = rx - ux * 6.5, ry - uy * 6.5
        parts.append(
            f'<line x1="{x1 + px:.1f}" y1="{y1 + py:.1f}" '
            f'x2="{x2 + px:.1f}" y2="{y2 + py:.1f}" '
            f'stroke="{t["ink_3"]}" stroke-width="1.15"/>'
        )
        parts.append(
            f'<line x1="{x1 - px:.1f}" y1="{y1 - py:.1f}" '
            f'x2="{x2 - px:.1f}" y2="{y2 - py:.1f}" '
            f'stroke="{t["ink_3"]}" stroke-width="1.15"/>'
        )

    # Prop guards, swept rotor arcs, and motor hubs
    for idx, (_, rx, ry, direction) in enumerate(rotors):
        spin_cls = "spin-cw" if direction == "cw" else "spin-ccw"
        parts.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="31.5" '
            f'fill="{t["canvas"]}" fill-opacity="0.72" '
            f'stroke="{t["border_strong"]}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="28.2" '
            f'fill="none" stroke="{t["border"]}" stroke-width="0.75"/>'
        )
        parts.append(
            f'<g class="{spin_cls}" style="transform-origin: {rx:.1f}px {ry:.1f}px">'
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="23.5" fill="none" '
            f'stroke="{t["ink_3"]}" stroke-width="0.9" stroke-dasharray="14 9 5 9" opacity="0.45"/>'
            f'<line x1="{rx - 21:.1f}" y1="{ry:.1f}" x2="{rx + 21:.1f}" y2="{ry:.1f}" '
            f'stroke="{t["ink_2"]}" stroke-width="1.25" stroke-linecap="round" opacity="0.45"/>'
            f'<line x1="{rx:.1f}" y1="{ry - 21:.1f}" x2="{rx:.1f}" y2="{ry + 21:.1f}" '
            f'stroke="{t["ink_3"]}" stroke-width="0.75" stroke-linecap="round" opacity="0.22"/>'
            f"</g>"
        )
        parts.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="5.6" '
            f'fill="{t["surface"]}" stroke="{t["ink"]}" stroke-width="1.35"/>'
        )
        core_fill = t["accent"] if idx < 2 else t["ink"]
        parts.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="1.7" fill="{core_fill}"/>'
        )

    # Central fuselage
    parts.append(
        f'<rect x="{cx - 14:.1f}" y="{cy - 22:.1f}" width="28" height="44" rx="8" '
        f'fill="{t["canvas"]}" stroke="{t["ink"]}" stroke-width="1.5"/>'
    )
    parts.append(
        f'<rect x="{cx - 9:.1f}" y="{cy - 11:.1f}" width="18" height="26" rx="3.5" '
        f'fill="{t["surface"]}" stroke="{t["border_strong"]}" stroke-width="1"/>'
    )
    # Front gimbal / camera module
    parts.append(
        f'<rect x="{cx - 6.5:.1f}" y="{cy - 25.5:.1f}" width="13" height="6" rx="2" '
        f'fill="{t["surface"]}" stroke="{t["ink"]}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy - 22.5:.1f}" r="2.0" fill="{t["accent"]}"/>'
    )
    # Center-of-gravity crosshair
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy + 2:.1f}" r="3.4" '
        f'fill="none" stroke="{t["ink_3"]}" stroke-width="0.9"/>'
    )
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy + 2:.1f}" r="1.1" fill="{t["ink"]}"/>'
    )

    # Dimension callout along bottom
    dim_y = cy + 90.0
    x_left = cx - arm
    x_right = cx + arm
    parts.append(
        f'<line x1="{x_left:.1f}" y1="{dim_y:.1f}" x2="{x_right:.1f}" y2="{dim_y:.1f}" '
        f'stroke="{t["ink_4"]}" stroke-width="0.8"/>'
    )
    parts.append(
        f'<line x1="{x_left:.1f}" y1="{dim_y - 3.5:.1f}" x2="{x_left:.1f}" y2="{dim_y + 3.5:.1f}" '
        f'stroke="{t["ink_4"]}" stroke-width="0.8"/>'
    )
    parts.append(
        f'<line x1="{x_right:.1f}" y1="{dim_y - 3.5:.1f}" x2="{x_right:.1f}" y2="{dim_y + 3.5:.1f}" '
        f'stroke="{t["ink_4"]}" stroke-width="0.8"/>'
    )
    parts.append(
        f'<rect x="{cx - 29:.1f}" y="{dim_y - 6:.1f}" width="58" height="12" fill="{t["canvas"]}"/>'
    )
    parts.append(
        f'<text x="{cx:.1f}" y="{dim_y + 3:.1f}" text-anchor="middle" '
        f'class="mono" font-size="8.5" fill="{t["ink_4"]}" letter-spacing="0.8">X-FRAME</text>'
    )

    return "\n    ".join(parts)


def generate_hero(theme_name: str) -> str:
    t = THEMES[theme_name]
    quad_svg = render_quadcopter(t, cx=728.0, cy=155.0)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="276" viewBox="0 0 880 276" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">José Castillo (@josete734) — UAS &amp; Systems Engineering</title>
  <desc id="hero-desc">Flight software, aerial computer vision and full-stack systems. EASA A1/A3 certified UAS pilot based in Spain.</desc>
  <defs>
    <clipPath id="card-clip">
      <rect x="0.5" y="0.5" width="879" height="275" rx="12"/>
    </clipPath>
    <pattern id="dot-grid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="8" cy="8" r="0.8" fill="{t['grid']}" opacity="{t['grid_opacity']}"/>
    </pattern>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    @keyframes spinCW {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes spinCCW {{
      from {{ transform: rotate(360deg); }}
      to {{ transform: rotate(0deg); }}
    }}
    @keyframes statusPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.4; }}
    }}
    .spin-cw {{ animation: spinCW 11s linear infinite; }}
    .spin-ccw {{ animation: spinCCW 11s linear infinite; }}
    .pulse {{ animation: statusPulse 3.6s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .spin-cw, .spin-ccw, .pulse {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#card-clip)">
    <!-- Base canvas -->
    <rect x="0" y="0" width="880" height="276" fill="{t['canvas']}"/>

    <!-- Top instrument strip -->
    <rect x="0" y="0" width="880" height="34" fill="{t['surface']}"/>
    <line x1="0" y1="34" x2="880" y2="34" stroke="{t['border']}" stroke-width="1"/>

    <text x="32" y="21" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_3']}">
      <tspan fill="{t['accent']}" font-weight="600">01</tspan> // UAS &amp; SYSTEMS ENGINEERING
    </text>

    <circle cx="696" cy="17" r="3.2" fill="{t['ok']}" class="pulse"/>
    <text x="848" y="21" text-anchor="end" class="mono" font-size="10.5" letter-spacing="1.1" fill="{t['ink_3']}">EASA A1/A3 · SPAIN</text>

    <!-- Right blueprint panel background -->
    <rect x="576" y="34" width="304" height="242" fill="url(#dot-grid)"/>
    <line x1="576" y1="34" x2="576" y2="276" stroke="{t['border']}" stroke-width="1"/>

    <!-- Subtle registration ticks on blueprint pane -->
    <path d="M588 52V46H594 M862 46H868V52 M588 258V264H594 M862 264H868V258"
          fill="none" stroke="{t['ink_4']}" stroke-width="0.9" opacity="0.6"/>
    <text x="598" y="55" class="mono" font-size="8.5" letter-spacing="1" fill="{t['ink_4']}">TOP VIEW</text>
    <text x="858" y="55" text-anchor="end" class="mono" font-size="8.5" letter-spacing="1" fill="{t['ink_4']}">CW / CCW</text>

    <!-- Quadcopter CAD schematic -->
    {quad_svg}

    <!-- Left typography pane -->
    <text x="32" y="72" class="mono" font-size="11" letter-spacing="0.9" fill="{t['ink_3']}">
      @josete734 <tspan fill="{t['border_strong']}">·</tspan> <tspan fill="{t['accent']}" font-weight="600">DRONE &amp; SOFTWARE ENGINEER</tspan>
    </text>

    <text x="32" y="122" class="sans" font-size="42" font-weight="700" letter-spacing="-1.4" fill="{t['ink']}">José Castillo</text>

    <text x="32" y="154" class="sans" font-size="14.5" font-weight="500" fill="{t['ink_2']}">Flight software, aerial computer vision &amp; full-stack systems.</text>
    <text x="32" y="177" class="sans" font-size="12.5" font-weight="400" fill="{t['ink_3']}">ES · Software de vuelo, visión aérea y sistemas generalistas.</text>

    <!-- Spec strip divider -->
    <line x1="32" y1="204" x2="544" y2="204" stroke="{t['border']}" stroke-width="1"/>

    <!-- Spec column 1 -->
    <text x="32" y="226" class="mono" font-size="9.5" letter-spacing="1.1" fill="{t['ink_3']}">FOCUS</text>
    <text x="32" y="247" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">UAS · CV · Full-Stack</text>

    <line x1="200" y1="217" x2="200" y2="253" stroke="{t['border']}" stroke-width="1"/>

    <!-- Spec column 2 -->
    <text x="218" y="226" class="mono" font-size="9.5" letter-spacing="1.1" fill="{t['ink_3']}">ACTIVE BUILD</text>
    <text x="218" y="247" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">Cometa (DJI Neo)</text>

    <line x1="382" y1="217" x2="382" y2="253" stroke="{t['border']}" stroke-width="1"/>

    <!-- Spec column 3 -->
    <text x="400" y="226" class="mono" font-size="9.5" letter-spacing="1.1" fill="{t['ink_3']}">LICENSE</text>
    <text x="400" y="247" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">AESA UAS A1/A3</text>
  </g>

  <!-- Crisp outer border -->
  <rect x="0.5" y="0.5" width="879" height="275" rx="12" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def generate_cometa(theme_name: str) -> str:
    t = THEMES[theme_name]
    nodes = [
        ("BLE GATT", "0xFFF0 pairing", False),
        ("Wi-Fi AP", "hidden SSID", False),
        ("SWUDP · WLM", "0x51 · 30 Hz ACK", True),
        ("PyAV HEVC", "1080p 30 fps", False),
        ("HUD + XInput", "250 ms interlock", False),
    ]
    box_w = 142
    box_h = 46
    gap = 26.5
    total_w = len(nodes) * box_w + (len(nodes) - 1) * gap  # 816
    start_x = (880 - total_w) / 2  # 32.0
    box_y = 116

    pipeline_parts: list[str] = []
    for i, (title, sub, highlight) in enumerate(nodes):
        bx = start_x + i * (box_w + gap)
        stroke = t["accent"] if highlight else t["border"]
        fill = t["accent_soft"] if highlight else t["surface"]
        title_color = t["accent"] if highlight else t["ink"]
        pipeline_parts.append(
            f'<rect x="{bx:.1f}" y="{box_y}" width="{box_w}" height="{box_h}" rx="7" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )
        pipeline_parts.append(
            f'<text x="{bx + box_w / 2:.1f}" y="{box_y + 20}" text-anchor="middle" '
            f'class="mono" font-size="11" font-weight="600" fill="{title_color}">{escape(title)}</text>'
        )
        pipeline_parts.append(
            f'<text x="{bx + box_w / 2:.1f}" y="{box_y + 36}" text-anchor="middle" '
            f'class="sans" font-size="10.5" fill="{t["ink_3"]}">{escape(sub)}</text>'
        )
        if i < len(nodes) - 1:
            ax1 = bx + box_w + 4.5
            ax2 = bx + box_w + gap - 4.5
            ay = box_y + box_h / 2
            pipeline_parts.append(
                f'<line x1="{ax1:.1f}" y1="{ay:.1f}" x2="{ax2 - 4:.1f}" y2="{ay:.1f}" '
                f'stroke="{t["border_strong"]}" stroke-width="1.2"/>'
            )
            pipeline_parts.append(
                f'<polygon points="{ax2:.1f},{ay:.1f} {ax2 - 5:.1f},{ay - 3:.1f} '
                f'{ax2 - 5:.1f},{ay + 3:.1f}" fill="{t["ink_4"]}"/>'
            )

    pipeline_svg = "\n  ".join(pipeline_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="214" viewBox="0 0 880 214" role="img" aria-labelledby="cometa-title cometa-desc">
  <title id="cometa-title">Featured System — Cometa</title>
  <desc id="cometa-desc">Independent desktop controller and live 1080p 30 fps HEVC viewer for the DJI Neo 1 on Windows and macOS without DJI Fly.</desc>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <rect x="0.5" y="0.5" width="879" height="213" rx="12" fill="{t['canvas']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Eyebrow + status chip -->
  <rect x="32" y="25" width="6" height="6" rx="1.5" fill="{t['accent']}"/>
  <text x="45" y="31.5" class="mono" font-size="10" font-weight="600" letter-spacing="1.2" fill="{t['accent']}">FEATURED SYSTEM</text>

  <rect x="596" y="18" width="252" height="22" rx="5" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="722" y="32.5" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="0.7" fill="{t['ink_3']}">PRIVATE REPO · PUBLIC RELEASE SOON</text>

  <!-- Title & summary -->
  <text x="32" y="68" class="sans" font-size="24" font-weight="700" letter-spacing="-0.6" fill="{t['ink']}">Cometa</text>
  <text x="136" y="66" class="mono" font-size="11.5" fill="{t['ink_3']}">v1.6 · Windows &amp; macOS · GPL-3.0</text>

  <text x="32" y="94" class="sans" font-size="13.5" fill="{t['ink_2']}">Independent controller and live 1080p 30 fps HEVC viewer for the DJI Neo 1 — without DJI Fly or Android.</text>

  <!-- Signal / protocol pipeline -->
  {pipeline_svg}

  <!-- Bottom metadata line -->
  <line x1="32" y1="178" x2="848" y2="178" stroke="{t['border']}" stroke-width="1"/>
  <text x="32" y="198" class="mono" font-size="10.5" fill="{t['ink_3']}">Python 3.13 · bleak · PyAV / FFmpeg · XInput · 344 tests on Windows CI</text>
  <text x="848" y="198" text-anchor="end" class="mono" font-size="10" fill="{t['ink_4']}">Independent project · Not affiliated with DJI</text>
</svg>
"""


def generate_focus(theme_name: str) -> str:
    t = THEMES[theme_name]
    cells = [
        (
            "01",
            "UAS & Flight Protocols",
            "BLE GATT pairing, hidden AP control & SWUDP telemetry.",
            "Desktop/handheld GCS interfaces, HUD & safety interlocks.",
            32,
            39,
        ),
        (
            "02",
            "Aerial Computer Vision",
            "Detection pipelines on live and recorded drone video.",
            "Dataset curation, ONNX / DirectML inference & flight replay.",
            472,
            39,
        ),
        (
            "03",
            "Hardware, Edge & Local AI",
            "Embedded prototyping (M5Stack, sensors, Zepp OS wearables).",
            "Self-hosted Linux infrastructure & local-first agent tooling.",
            32,
            149,
        ),
        (
            "04",
            "Full-Stack Engineering",
            "End-to-end web & native apps (TypeScript, Next.js, SwiftUI).",
            "Python tooling, PostgreSQL, CI/CD & desktop packaging.",
            472,
            149,
        ),
    ]

    cell_parts: list[str] = []
    for num, title, l1, l2, x, y in cells:
        cell_parts.append(
            f'<text x="{x}" y="{y}" class="mono" font-size="10.5" font-weight="600" '
            f'letter-spacing="0.8" fill="{t["accent"]}">{escape(num)}</text>'
        )
        cell_parts.append(
            f'<text x="{x + 24}" y="{y}" class="sans" font-size="14" font-weight="600" '
            f'letter-spacing="-0.2" fill="{t["ink"]}">{escape(title)}</text>'
        )
        cell_parts.append(
            f'<text x="{x}" y="{y + 25}" class="sans" font-size="12.5" fill="{t["ink_2"]}">{escape(l1)}</text>'
        )
        cell_parts.append(
            f'<text x="{x}" y="{y + 44}" class="sans" font-size="12.5" fill="{t["ink_3"]}">{escape(l2)}</text>'
        )

    cells_svg = "\n  ".join(cell_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="220" viewBox="0 0 880 220" role="img" aria-labelledby="focus-title focus-desc">
  <title id="focus-title">Engineering Focus Areas</title>
  <desc id="focus-desc">Four core areas: UAS and Flight Protocols, Aerial Computer Vision, Hardware Edge and Local AI, and Full-Stack Engineering.</desc>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <rect x="0.5" y="0.5" width="879" height="219" rx="12" fill="{t['canvas']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Clean 2x2 hairline grid -->
  <line x1="440" y1="0.5" x2="440" y2="219.5" stroke="{t['border']}" stroke-width="1"/>
  <line x1="0.5" y1="110" x2="879.5" y2="110" stroke="{t['border']}" stroke-width="1"/>

  {cells_svg}
</svg>
"""


def write_and_validate(path: Path, svg: str) -> None:
    ET.fromstring(svg)  # Fail loudly if XML is ever malformed
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        write_and_validate(ASSETS_DIR / f"hero-{theme}.svg", generate_hero(theme))
        write_and_validate(ASSETS_DIR / f"cometa-{theme}.svg", generate_cometa(theme))
        write_and_validate(ASSETS_DIR / f"focus-{theme}.svg", generate_focus(theme))
    print(f"Generated and XML-validated 6 SVG assets in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
