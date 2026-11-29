#!/usr/bin/env python3
"""Generate the self-hosted README artwork for github.com/LucioDev404.

The profile README borrows the visual language of luciotavanti.com: ink #08070c,
violet #b08cff / #7c4dff, signal #7be0a8, Instrument Serif for display and
Hanken Grotesk for UI text. GitHub strips custom CSS, so the identity lives in
these SVGs; the fonts are embedded as data URIs because an SVG loaded through
an <img> tag cannot fetch external resources.

Run from anywhere: python3 scripts/gen_readme_assets.py
Requires fonttools (pip install fonttools) for text measurement.
"""
from __future__ import annotations

import base64
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "assets" / "fonts"
OUT_DIR = ROOT / "assets"

INK = "#08070c"
BONE = "#edeaf5"
MUTED = "#aca6bd"
FAINT = "#8b85a0"
VIOLET = "#b08cff"
VIOLET_DEEP = "#7c4dff"
SIGNAL = "#7be0a8"

SERIF = FONT_DIR / "instrument-serif-latin.woff2"
SERIF_ITALIC = FONT_DIR / "instrument-serif-latin-italic.woff2"
SANS = FONT_DIR / "hanken-grotesk-latin.woff2"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

_width_cache: dict[tuple[str, str, float], float] = {}
_font_cache: dict[str, TTFont] = {}


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


FONT_FACES = {
    "serif": f"@font-face{{font-family:'Instrument Serif';src:url(\"data:font/woff2;base64,{b64(SERIF)}\") format('woff2');font-weight:400;font-style:normal;font-display:swap}}",
    "serif-italic": f"@font-face{{font-family:'Instrument Serif';src:url(\"data:font/woff2;base64,{b64(SERIF_ITALIC)}\") format('woff2');font-weight:400;font-style:italic;font-display:swap}}",
    "sans": f"@font-face{{font-family:'Hanken Grotesk';src:url(\"data:font/woff2;base64,{b64(SANS)}\") format('woff2');font-weight:100 900;font-style:normal;font-display:swap}}",
}


def font_css(faces: tuple[str, ...] = ("serif", "serif-italic", "sans")) -> str:
    return "\n".join(FONT_FACES[face] for face in faces)


def width(text: str, font_path: Path, size: float) -> float:
    """Advance width in px, without kerning or letter-spacing."""
    key = (str(font_path), text, size)
    if key in _width_cache:
        return _width_cache[key]
    font = _font_cache.setdefault(str(font_path), TTFont(font_path))
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upem = font["head"].unitsPerEm
    total = 0
    for ch in text:
        glyph = cmap.get(ord(ch))
        if glyph is not None:
            total += hmtx[glyph][0]
    value = total / upem * size
    _width_cache[key] = value
    return value


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def hero_svg() -> str:
    eyebrow = "ITALY / DEVELOPMENT · SECURITY"
    name_size = 120
    lede_size = 20
    lede_x = 72
    max_text_x = 700

    lucio_w = width("Lucio ", SERIF, name_size)
    tavanti_w = width("Tavanti", SERIF_ITALIC, name_size)
    assert lede_x + lucio_w + tavanti_w < max_text_x, "name overflows the art column"

    lines = [
        "I write software and work in cybersecurity —",
        "not as two separate things. I build knowing",
        "where things break, and defend systems I know from the inside.",
    ]
    for line in lines:
        assert lede_x + width(line, SANS, lede_size) < max_text_x, f"lede overflows: {line}"

    eyebrow_w = width(eyebrow, SANS, 12) + len(eyebrow) * 2.4
    assert lede_x + eyebrow_w < 500, "eyebrow overflows"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="420" viewBox="0 0 1200 420" role="img" aria-labelledby="hero-title">
  <title id="hero-title">Lucio Tavanti — software development and cybersecurity, Italy</title>
  <defs>
    <style>{font_css()}</style>
    <radialGradient id="bloom" cx="50%" cy="-10%" r="80%">
      <stop offset="0" stop-color="{VIOLET_DEEP}" stop-opacity=".2"/>
      <stop offset=".45" stop-color="{VIOLET_DEEP}" stop-opacity=".06"/>
      <stop offset=".7" stop-color="{VIOLET_DEEP}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity=".34"/>
      <stop offset=".55" stop-color="{VIOLET}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="scan" width="1" height="3" patternUnits="userSpaceOnUse">
      <rect width="1" height="1" fill="{BONE}" fill-opacity=".035"/>
    </pattern>
  </defs>

  <rect width="1200" height="420" fill="{INK}"/>
  <rect width="1200" height="420" fill="url(#bloom)"/>
  <rect width="1200" height="420" fill="url(#scan)"/>

  <!-- orbit: the favicon motif, held low so it stays behind the type -->
  <g transform="translate(985 205)" fill="none">
    <circle r="150" stroke="{VIOLET}" stroke-opacity=".08"/>
    <ellipse rx="150" ry="54" stroke="{VIOLET}" stroke-opacity=".22"/>
    <ellipse rx="150" ry="54" stroke="{VIOLET}" stroke-opacity=".16" transform="rotate(60)"/>
    <ellipse rx="150" ry="54" stroke="{VIOLET}" stroke-opacity=".12" transform="rotate(120)"/>
    <circle r="96" stroke="{VIOLET}" stroke-opacity=".1" stroke-dasharray="2 7"/>
    <circle cx="120" cy="32" r="18" fill="{SIGNAL}" fill-opacity=".06"/>
    <circle cx="120" cy="32" r="10" fill="{SIGNAL}" fill-opacity=".16">
      <animate attributeName="fill-opacity" values=".16;.05;.16" dur="4.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="120" cy="32" r="4" fill="{SIGNAL}"/>
    <circle cx="-120" cy="-32" r="2.5" fill="{VIOLET}" fill-opacity=".8"/>
  </g>

  <!-- eyebrow -->
  <circle cx="76" cy="82" r="3" fill="{SIGNAL}"/>
  <circle cx="76" cy="82" r="7" fill="none" stroke="{SIGNAL}" stroke-opacity=".2">
    <animate attributeName="stroke-opacity" values=".2;.05;.2" dur="4.2s" repeatCount="indefinite"/>
  </circle>
  <text x="92" y="86" font-family="Hanken Grotesk" font-size="12" font-weight="500" letter-spacing="2.4" fill="{MUTED}"><tspan fill="{MUTED}">ITALY</tspan><tspan fill="{FAINT}"> / </tspan><tspan fill="{MUTED}">DEVELOPMENT · SECURITY</tspan></text>

  <!-- name: bone roman, violet italic, exactly as on the site -->
  <text x="{lede_x}" y="204" font-family="Instrument Serif" font-size="{name_size}" letter-spacing="-2.4" fill="{BONE}">Lucio <tspan font-style="italic" fill="{VIOLET}">Tavanti</tspan></text>

  <!-- lede -->
  <text x="{lede_x}" y="262" font-family="Hanken Grotesk" font-size="{lede_size}" font-weight="400" fill="{MUTED}">I write software and work in cybersecurity —</text>
  <text x="{lede_x}" y="290" font-family="Hanken Grotesk" font-size="{lede_size}" font-weight="400" fill="{MUTED}">not as two separate things. I build <tspan fill="{BONE}" font-weight="600">knowing</tspan></text>
  <text x="{lede_x}" y="318" font-family="Hanken Grotesk" font-size="{lede_size}" font-weight="400" fill="{MUTED}"><tspan fill="{BONE}" font-weight="600">where things break</tspan>, and defend systems I know from the inside.</text>

  <!-- hairline + footer meta -->
  <rect x="{lede_x}" y="366" width="1056" height="1" fill="url(#rule)"/>
  <text x="{lede_x}" y="394" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{FAINT}">LUCIOTAVANTI.COM</text>
  <text x="1128" y="394" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{FAINT}">ITALY · 2026</text>
</svg>
"""


STACK = [
    ("Web", ["HTML", "CSS", "JavaScript", "TypeScript", "React", "React Native", "Expo"]),
    ("Backend & data", ["PHP", "MySQL"]),
    ("Mobile", ["Flutter", "Dart"]),
    ("Systems", ["Linux", "Docker", "shell", "Git"]),
    ("Security", ["IPv4 networking", "segmentation", "exposed services", "CVE reading"]),
    ("Monitoring", ["Wazuh"]),
    ("Interface", ["type hierarchy", "palettes & contrast", "mobile UI states"]),
]


def stack_svg() -> str:
    """Chips laid out from measured advance widths, so nothing clips."""
    width_total = 1200
    pad_x = 72
    label_w = 150          # label column, right-aligned
    chip_h = 30
    chip_pad = 12
    gap = 8
    row_gap = 14
    top = 74               # below the eyebrow rule
    label_size = 11
    chip_size = 12
    chip_tracking = 0.6

    def chip_width(text: str) -> float:
        return width(text, SANS, chip_size) + len(text) * chip_tracking + chip_pad * 2

    rows = []
    y = top
    max_right = pad_x
    for label, items in STACK:
        x = pad_x + label_w + 24
        placed = []
        for item in items:
            w = chip_width(item)
            if x + w > width_total - pad_x:
                raise AssertionError(f"chip overflows the row: {item}")
            placed.append((x, w, item))
            x += w + gap
            max_right = max(max_right, x - gap)
        rows.append((y, label, placed))
        y += chip_h + row_gap

    height = int(y + 30)

    body = []
    for row_y, label, placed in rows:
        body.append(
            f'  <text x="{pad_x + label_w}" y="{row_y + 20}" text-anchor="end" '
            f'font-family="{MONO}" font-size="{label_size}" letter-spacing="1.4" '
            f'fill="{FAINT}">{esc(label.upper())}</text>'
        )
        for x, w, item in placed:
            body.append(
                f'  <rect x="{x:.1f}" y="{row_y}" width="{w:.1f}" height="{chip_h}" rx="6" '
                f'fill="{VIOLET}" fill-opacity=".07" stroke="{VIOLET}" stroke-opacity=".26"/>'
            )
            body.append(
                f'  <text x="{x + w / 2:.1f}" y="{row_y + 19.5}" text-anchor="middle" '
                f'font-family="Hanken Grotesk" font-size="{chip_size}" '
                f'letter-spacing="{chip_tracking}" fill="{BONE}">{esc(item)}</text>'
            )

    assert max_right <= width_total - pad_x, "stack chips exceed the art box"
    chips = "\n".join(body)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="stack-title">
  <title id="stack-title">Technology: web, backend, mobile, systems, security, monitoring, interface</title>
  <defs>
    <style>{font_css(("sans",))}</style>
    <radialGradient id="stackbloom" cx="18%" cy="-20%" r="70%">
      <stop offset="0" stop-color="{VIOLET_DEEP}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{VIOLET_DEEP}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="stackrule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity=".34"/>
      <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="1200" height="{height}" fill="{INK}"/>
  <rect width="1200" height="{height}" fill="url(#stackbloom)"/>

  <text x="{pad_x}" y="34" font-family="{MONO}" font-size="11" letter-spacing="2.2" fill="{VIOLET}">01 — WHAT I WORK WITH</text>
  <rect x="{pad_x}" y="48" width="{width_total - pad_x * 2}" height="1" fill="url(#stackrule)"/>

{chips}
</svg>
"""


def footer_svg() -> str:
    line1 = "Build knowing where things break."
    assert width(line1, SERIF_ITALIC, 34) < 900, "footer line overflows"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="150" viewBox="0 0 1200 150" role="img" aria-labelledby="footer-title">
  <title id="footer-title">luciotavanti.com — © 2026 Lucio Tavanti, Italy</title>
  <defs>
    <style>{font_css(("serif-italic",))}</style>
    <linearGradient id="hairline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/>
      <stop offset=".5" stop-color="{VIOLET}" stop-opacity=".34"/>
      <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="footglow" cx="50%" cy="120%" r="70%">
      <stop offset="0" stop-color="{VIOLET_DEEP}" stop-opacity=".14"/>
      <stop offset="1" stop-color="{VIOLET_DEEP}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="1" height="3" patternUnits="userSpaceOnUse">
      <rect width="1" height="1" fill="{BONE}" fill-opacity=".035"/>
    </pattern>
  </defs>

  <rect width="1200" height="150" fill="{INK}"/>
  <rect width="1200" height="150" fill="url(#footglow)"/>
  <rect width="1200" height="150" fill="url(#scan)"/>
  <rect x="0" y="0" width="1200" height="1" fill="url(#hairline)"/>

  <g transform="translate(600 32)" fill="none">
    <circle r="16" stroke="{VIOLET}" stroke-opacity=".5"/>
    <circle r="23" stroke="{VIOLET}" stroke-opacity=".14"/>
    <circle cx="12" cy="-7" r="3" fill="{SIGNAL}"/>
  </g>

  <text x="600" y="88" text-anchor="middle" font-family="Instrument Serif" font-style="italic" font-size="34" fill="{BONE}">{esc(line1)}</text>
  <text x="600" y="114" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="2.2" fill="{FAINT}">LUCIOTAVANTI.COM · GITHUB.COM/LUCIODEV404</text>
  <text x="600" y="133" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{FAINT}">© 2026 LUCIO TAVANTI · ITALY</text>
</svg>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "hero.svg").write_text(hero_svg(), encoding="utf-8")
    (OUT_DIR / "stack.svg").write_text(stack_svg(), encoding="utf-8")
    (OUT_DIR / "footer.svg").write_text(footer_svg(), encoding="utf-8")
    for name in ("hero.svg", "stack.svg", "footer.svg"):
        path = OUT_DIR / name
        print(f"{name}: {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
