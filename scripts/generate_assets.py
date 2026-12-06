#!/usr/bin/env python3
"""Generate the local, dependency-free artwork for the GitHub profile."""

from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

PALETTES = {
    "light": {
        "bg": "#F3F2ED",
        "panel": "#E8ECE5",
        "ink": "#17201B",
        "muted": "#5C6860",
        "line": "#C9D0C7",
        "grid": "#D8DED5",
        "accent": "#D95530",
        "teal": "#347568",
    },
    "dark": {
        "bg": "#111713",
        "panel": "#18211B",
        "ink": "#ECF1EA",
        "muted": "#9AA69D",
        "line": "#334239",
        "grid": "#263229",
        "accent": "#FF7954",
        "teal": "#77BFAE",
    },
}


def attrs(**values):
    return " ".join(
        f'{key.rstrip("_").replace("_", "-")}="{escape(str(value), quote=True)}"'
        for key, value in values.items()
        if value is not None
    )


def text(
    x,
    y,
    value,
    *,
    size=16,
    fill="",
    weight=400,
    family=SANS,
    spacing=None,
    anchor=None,
    opacity=None,
):
    return (
        f"<text {
            attrs(
                x=x,
                y=y,
                fill=fill,
                font_size=size,
                font_weight=weight,
                font_family=family,
                letter_spacing=spacing,
                text_anchor=anchor,
                opacity=opacity,
            )
        }>"
        f"{escape(value)}</text>"
    )


def line(x1, y1, x2, y2, color, *, width=1, dash=None, opacity=None):
    return f"<line {
        attrs(
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
            stroke=color,
            stroke_width=width,
            stroke_dasharray=dash,
            opacity=opacity,
        )
    }/>"


def circle(cx, cy, r, *, fill="none", stroke=None, width=None, opacity=None):
    return f"<circle {attrs(cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=width, opacity=opacity)}/>"


def document(name, title, description, width, height, body):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{name}-title {name}-desc" shape-rendering="geometricPrecision">
  <title id="{name}-title">{escape(title)}</title>
  <desc id="{name}-desc">{escape(description)}</desc>
  {body}
</svg>
"""
    ET.fromstring(svg)
    return svg


def banner(mode, p):
    parts = [
        f'<rect width="1200" height="360" fill="{p["bg"]}"/>',
        f'<rect x="0.5" y="0.5" width="1199" height="359" fill="none" stroke="{p["line"]}"/>',
        text(
            64,
            59,
            "SOFTWARE / AI / AUTONOMY",
            size=12,
            fill=p["teal"],
            weight=650,
            family=MONO,
            spacing=2.2,
        ),
        f'<rect x="64" y="82" width="42" height="4" fill="{p["accent"]}"/>',
        text(
            62, 157, "José Castillo", size=64, fill=p["ink"], weight=680, spacing=-1.8
        ),
        text(
            64,
            201,
            "Generalist software & AI engineer",
            size=25,
            fill=p["ink"],
            weight=450,
        ),
        text(
            64,
            239,
            "Building systems that sense, decide and fly.",
            size=18,
            fill=p["muted"],
        ),
        line(64, 275, 662, 275, p["line"]),
        circle(69, 309, 4, fill=p["accent"]),
        text(
            84,
            314,
            "SPAIN",
            size=12,
            fill=p["ink"],
            weight=600,
            family=MONO,
            spacing=1.1,
        ),
        line(161, 298, 161, 315, p["line"]),
        text(
            180,
            314,
            "EASA / AESA UAS PILOT (A1/A3)",
            size=12,
            fill=p["muted"],
            weight=500,
            family=MONO,
            spacing=0.45,
        ),
        f'<rect x="724" y="36" width="420" height="288" fill="{p["panel"]}" stroke="{p["line"]}"/>',
        text(
            750,
            65,
            "AUTONOMY / LOOP",
            size=11,
            fill=p["muted"],
            weight=600,
            family=MONO,
            spacing=1.35,
        ),
        text(1117, 65, "01—03", size=11, fill=p["muted"], family=MONO, anchor="end"),
    ]

    # Restrained registration marks make the panel feel engineered, not decorative.
    for x in range(750, 1130, 48):
        for y in range(94, 294, 48):
            parts.append(
                f'<path d="M{x - 3} {y}h6M{x} {y - 3}v6" stroke="{p["grid"]}" stroke-width="1"/>'
            )

    parts.extend(
        [
            circle(942, 184, 100, stroke=p["line"], width=1),
            circle(942, 184, 69, stroke=p["line"], width=1),
            line(942, 91, 942, 278, p["line"], opacity=0.7),
            line(849, 184, 1035, 184, p["line"], opacity=0.7),
            f'<path d="M762 253 C823 252 819 111 884 139 S980 267 1109 105" fill="none" stroke="{p["teal"]}" stroke-width="2" stroke-dasharray="5 7"/>',
            circle(770, 248, 5, fill=p["panel"], stroke=p["teal"], width=2),
            circle(1089, 126, 5, fill=p["accent"]),
            f'<path d="M893 151v-17h17 M974 134h17v17 M991 201v17h-17 M910 218h-17v-17" fill="none" stroke="{p["ink"]}" stroke-width="2"/>',
            circle(942, 184, 31, fill=p["bg"], stroke=p["accent"], width=1.5),
            text(
                942,
                191,
                "JC",
                size=21,
                fill=p["ink"],
                weight=700,
                family=MONO,
                anchor="middle",
                spacing=1,
            ),
            f'<rect x="757" y="278" width="90" height="25" fill="{p["bg"]}" stroke="{p["line"]}"/>',
            text(
                802,
                295,
                "SENSE",
                size=10,
                fill=p["ink"],
                weight=600,
                family=MONO,
                anchor="middle",
                spacing=1,
            ),
            f'<path d="M847 290h34m-5-4 5 4-5 4" fill="none" stroke="{p["muted"]}"/>',
            f'<rect x="881" y="278" width="94" height="25" fill="{p["bg"]}" stroke="{p["line"]}"/>',
            text(
                928,
                295,
                "DECIDE",
                size=10,
                fill=p["ink"],
                weight=600,
                family=MONO,
                anchor="middle",
                spacing=1,
            ),
            f'<path d="M975 290h34m-5-4 5 4-5 4" fill="none" stroke="{p["muted"]}"/>',
            f'<rect x="1009" y="278" width="105" height="25" fill="{p["bg"]}" stroke="{p["line"]}"/>',
            text(
                1061,
                295,
                "ACT / FLY",
                size=10,
                fill=p["accent"],
                weight=650,
                family=MONO,
                anchor="middle",
                spacing=0.8,
            ),
        ]
    )
    return document(
        f"banner-{mode}",
        "José Castillo — software, AI and autonomy",
        "Generalist software and AI engineer in Spain. EASA/AESA UAS pilot, A1/A3. Building systems that sense, decide and fly.",
        1200,
        360,
        "\n  ".join(parts),
    )


def systems(mode, p):
    columns = [
        (
            "01",
            "UAS & AERIAL SYSTEMS",
            [
                "Flight control software",
                "BLE / UDP telemetry",
                "1080p HEVC · PyAV / FFmpeg",
                "Ground-control interfaces",
            ],
        ),
        (
            "02",
            "VISION & EDGE INFERENCE",
            [
                "YOLO detection + segmentation",
                "Custom datasets",
                "Real-time video pipelines",
                "ONNX / DirectML",
            ],
        ),
        (
            "03",
            "APPLIED AI & MODELS",
            [
                "Local-first LLMs",
                "Autonomous agent workflows",
                "Inference pipelines",
            ],
        ),
    ]
    parts = [
        text(
            0,
            18,
            "CAPABILITY MAP / FROM SIGNAL TO ACTION",
            size=11,
            fill=p["muted"],
            weight=600,
            family=MONO,
            spacing=1.8,
        ),
        line(0, 36, 1200, 36, p["line"]),
        line(400, 58, 400, 255, p["line"]),
        line(800, 58, 800, 255, p["line"]),
    ]
    for index, (number, heading, rows) in enumerate(columns):
        x = index * 400
        parts.extend(
            [
                text(
                    x,
                    69,
                    number,
                    size=12,
                    fill=p["accent"],
                    weight=700,
                    family=MONO,
                    spacing=1,
                ),
                text(
                    x + 39, 69, heading, size=18, fill=p["ink"], weight=680, spacing=0.2
                ),
                f'<rect x="{x}" y="87" width="30" height="3" fill="{p["teal"]}"/>',
            ]
        )
        for row, value in enumerate(rows):
            y = 124 + row * 34
            parts.extend(
                [
                    line(x, y - 5, x + 10, y - 5, p["accent"], width=1.5),
                    text(x + 22, y, value, size=16, fill=p["muted"], weight=430),
                ]
            )
    return document(
        f"systems-{mode}",
        "Capability map — from signal to action",
        "UAS and aerial systems; YOLO vision and edge inference; applied AI and local models.",
        1200,
        270,
        "\n  ".join(parts),
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, palette in PALETTES.items():
        for name, render in (("banner", banner), ("systems", systems)):
            path = OUT / f"{name}-{mode}.svg"
            path.write_text(render(mode, palette), encoding="utf-8")
            print(path.relative_to(Path(__file__).resolve().parent.parent))


if __name__ == "__main__":
    main()
