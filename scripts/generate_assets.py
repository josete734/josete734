#!/usr/bin/env python3
"""Generate Light/Dark profile banners and the det_castillo GitHub avatar."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONTS_DIR = ROOT.parent / "josecastillo-org" / "assets" / "fonts"
GEIST_SANS = FONTS_DIR / "geist.woff2"
GEIST_MONO = FONTS_DIR / "geist-mono.woff2"

PALETTES = {
    "dark": {
        "bg": "#0c0e0e",
        "border": "#2a302f",
        "dot": "#919b95",
        "dot_opacity": "0.20",
        "glow": "#ffac29",
        "glow_opacity": "0.07",
        "ink": "#f3f4ef",
        "muted": "#b7bdbb",
        "subtle": "#959e9a",
        "accent": "#ffac29",
        "led": "#84df9d",
    },
    "light": {
        "bg": "#f7f6f2",
        "border": "#dcd9cf",
        "dot": "#57564f",
        "dot_opacity": "0.18",
        "glow": "#e85d1a",
        "glow_opacity": "0.06",
        "ink": "#111312",
        "muted": "#454742",
        "subtle": "#63655e",
        "accent": "#e85d1a",
        "led": "#16a34a",
    },
}


class VectorTextRenderer:
    """Shape text with HarfBuzz + Geist fonts into crisp SVG paths."""

    def __init__(self) -> None:
        self._hb = shutil.which("hb-shape")
        self._fonts: dict[tuple[str, int], tuple[Path, TTFont]] = {}
        self._tmp = tempfile.TemporaryDirectory()

    def _get_font(self, family: str, weight: int) -> tuple[Path, TTFont]:
        key = (family, weight)
        if key in self._fonts:
            return self._fonts[key]
        src = GEIST_MONO if family == "mono" else GEIST_SANS
        tt = TTFont(src)
        if "fvar" in tt:
            tt = instantiateVariableFont(tt, {"wght": weight})
        ttf_path = Path(self._tmp.name) / f"{family}-{weight}.ttf"
        tt.flavor = None
        tt.save(ttf_path)
        self._fonts[key] = (ttf_path, tt)
        return ttf_path, tt

    def render(
        self,
        text: str,
        *,
        x: float,
        y: float,
        size: float,
        fill: str,
        family: str = "sans",
        weight: int = 500,
        tracking_em: float = 0.0,
        anchor: str = "start",
    ) -> tuple[str, float]:
        if not self._hb or not GEIST_SANS.exists() or not GEIST_MONO.exists():
            return self._fallback_text(
                text, x=x, y=y, size=size, fill=fill, family=family, weight=weight, anchor=anchor
            ), 0.0

        ttf_path, tt = self._get_font(family, weight)
        upem = tt["head"].unitsPerEm
        scale = size / upem
        gs = tt.getGlyphSet()
        glyph_order = tt.getGlyphOrder()

        raw = subprocess.check_output(
            [self._hb, str(ttf_path), "--output-format=json", "--no-clusters", text],
            text=True,
        )
        shaped = json.loads(raw)

        extra_adv = tracking_em * size
        total_w = 0.0
        for i, item in enumerate(shaped):
            total_w += item["ax"] * scale
            if i < len(shaped) - 1:
                total_w += extra_adv

        cursor_x = x
        if anchor == "end":
            cursor_x = x - total_w
        elif anchor == "middle":
            cursor_x = x - total_w / 2.0

        parts: list[str] = []
        for i, item in enumerate(shaped):
            gname = item.get("g")
            if isinstance(gname, int):
                gname = glyph_order[gname]
            gx = cursor_x + item["dx"] * scale
            gy = y - item["dy"] * scale
            pen = SVGPathPen(gs)
            tpen = TransformPen(pen, (scale, 0, 0, -scale, gx, gy))
            gs[gname].draw(tpen)
            cmds = pen.getCommands()
            if cmds:
                parts.append(cmds)
            cursor_x += item["ax"] * scale
            if i < len(shaped) - 1:
                cursor_x += extra_adv

        if not parts:
            return "", total_w
        d = " ".join(parts)
        return f'<path d="{d}" fill="{fill}"/>', total_w

    @staticmethod
    def _fallback_text(
        text: str,
        *,
        x: float,
        y: float,
        size: float,
        fill: str,
        family: str,
        weight: int,
        anchor: str,
    ) -> str:
        ff = (
            "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
            if family == "mono"
            else "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif"
        )
        return (
            f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
            f'font-weight="{weight}" font-family="{ff}" text-anchor="{anchor}">'
            f"{escape(text)}</text>"
        )


def render_banner(mode: str, p: dict[str, str], shaper: VectorTextRenderer) -> str:
    w, h = 1200, 240
    parts: list[str] = [
        f"""<defs>
    <pattern id="grid-{mode}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="11" cy="11" r="0.9" fill="{p['dot']}" fill-opacity="{p['dot_opacity']}"/>
    </pattern>
    <radialGradient id="glow-{mode}" cx="88%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="{p['glow_opacity']}"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>""",
        """<style>
    @keyframes cursor-pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.48; }
    }
    .cursor { animation: cursor-pulse 3.2s ease-in-out infinite; }
    @media (prefers-reduced-motion: reduce) {
      .cursor { animation: none; }
    }
  </style>""",
        f'<rect width="{w}" height="{h}" rx="8" fill="{p["bg"]}"/>',
        f'<rect width="{w}" height="{h}" rx="8" fill="url(#grid-{mode})"/>',
        f'<rect width="{w}" height="{h}" rx="8" fill="url(#glow-{mode})"/>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="7.5" fill="none" stroke="{p["border"]}"/>',
        # Status LED + kicker
        f'<circle cx="62" cy="54" r="4.5" fill="{p["led"]}"/>',
    ]

    kicker_svg, _ = shaper.render(
        "OPEN TO ROLES & COLLABORATION / EU · REMOTE",
        x=76,
        y=58.5,
        size=13,
        fill=p["muted"],
        family="mono",
        weight=500,
        tracking_em=0.055,
    )
    parts.append(kicker_svg)

    # Display name + signature underscore block
    name_svg, name_w = shaper.render(
        "José Castillo",
        x=56,
        y=137,
        size=66,
        fill=p["ink"],
        family="sans",
        weight=660,
        tracking_em=-0.042,
    )
    parts.append(name_svg)
    bar_x = 56 + name_w + 4
    parts.append(
        f'<rect class="cursor" x="{bar_x:.1f}" y="131" width="28" height="6" rx="0.5" fill="{p["accent"]}"/>'
    )

    # Role subtitle with accent separator dot
    role_left, w1 = shaper.render(
        "Software Engineer ",
        x=58,
        y=181,
        size=21,
        fill=p["muted"],
        family="sans",
        weight=460,
        tracking_em=-0.015,
    )
    parts.append(role_left)
    role_dot, w2 = shaper.render(
        "·",
        x=58 + w1 + 2,
        y=181,
        size=21,
        fill=p["accent"],
        family="sans",
        weight=700,
    )
    parts.append(role_dot)
    role_right, _ = shaper.render(
        " UAS Pilot (A1/A3 · A2)",
        x=58 + w1 + w2 + 4,
        y=181,
        size=21,
        fill=p["muted"],
        family="sans",
        weight=460,
        tracking_em=-0.015,
    )
    parts.append(role_right)

    # Right-side det_castillo target mark + josecastillo.org
    # Exact target geometry (32x32 scaled 2.125x -> 68x68, spanning x=1072..1140)
    parts.append(
        f'<g transform="translate(1072, 62) scale(2.125)" fill="none" stroke="{p["accent"]}" stroke-linecap="square">'
        '<path d="M2 12V2h10m8 0h10v10M2 20v10h10m8 0h10V20" stroke-width="2.4"/>'
        '<path d="M16 8v16M8 16h16" stroke-width="2"/>'
        "</g>"
    )
    domain_svg, _ = shaper.render(
        "josecastillo.org",
        x=1140,
        y=181,
        size=14,
        fill=p["subtle"],
        family="mono",
        weight=500,
        anchor="end",
    )
    parts.append(domain_svg)

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="banner-{mode}-title banner-{mode}-desc" '
        f'shape-rendering="geometricPrecision">\n'
        f'  <title id="banner-{mode}-title">José Castillo — Software Engineer and UAS Pilot</title>\n'
        f'  <desc id="banner-{mode}-desc">Open to roles and collaboration, EU remote. Software Engineer, UAS Pilot (A1/A3, A2). josecastillo.org.</desc>\n  '
        + "\n  ".join(parts)
        + "\n</svg>\n"
    )
    ET.fromstring(svg)
    return svg


def render_avatar_png(out_path: Path) -> None:
    """Generate the 800x800 det_castillo target avatar PNG at 2x supersampling."""
    size = 1600
    img = Image.new("RGBA", (size, size), (12, 14, 14, 255))
    draw = ImageDraw.Draw(img)

    # Subtle dot grid matching josecastillo.org
    step = 96
    for gx in range(48, size, step):
        for gy in range(48, size, step):
            draw.ellipse((gx - 4, gy - 4, gx + 4, gy + 4), fill=(52, 58, 56, 255))

    # Inner dark studio disk + subtle hairline ring
    pad = 240
    draw.ellipse((pad, pad, size - pad, size - pad), fill=(17, 20, 19, 255), outline=(42, 48, 47, 255), width=8)

    # Crisp amber target crosshair (#ffac29) centered inside circular safe zone
    amber = (255, 172, 41, 255)
    t = 540
    b = 1060
    arm = 168
    sw = 42
    # Four corner brackets
    # Top-left
    draw.rectangle((t, t, t + arm, t + sw), fill=amber)
    draw.rectangle((t, t, t + sw, t + arm), fill=amber)
    # Top-right
    draw.rectangle((b - arm, t, b, t + sw), fill=amber)
    draw.rectangle((b - sw, t, b, t + arm), fill=amber)
    # Bottom-left
    draw.rectangle((t, b - sw, t + arm, b), fill=amber)
    draw.rectangle((t, b - arm, t + sw, b), fill=amber)
    # Bottom-right
    draw.rectangle((b - arm, b - sw, b, b), fill=amber)
    draw.rectangle((b - sw, b - arm, b, b), fill=amber)
    # Center plus
    cx = size // 2
    plus_half = 138
    plus_w = 34
    draw.rectangle((cx - plus_w // 2, cx - plus_half, cx + plus_w // 2, cx + plus_half), fill=amber)
    draw.rectangle((cx - plus_half, cx - plus_w // 2, cx + plus_half, cx + plus_w // 2), fill=amber)

    final = img.convert("RGB").resize((800, 800), Image.Resampling.LANCZOS)
    final.save(out_path, optimize=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shaper = VectorTextRenderer()
    for mode, palette in PALETTES.items():
        path = OUT / f"banner-{mode}.svg"
        path.write_text(render_banner(mode, palette, shaper), encoding="utf-8")
        print(path.relative_to(ROOT))
    av_path = OUT / "avatar-det-castillo.png"
    render_avatar_png(av_path)
    print(av_path.relative_to(ROOT))


if __name__ == "__main__":
    main()
