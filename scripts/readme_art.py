"""Drawing kit for the generated profile artwork in ``assets/``.

The palette and the type are luciotavanti.com's own. The stylesheet's tokens are
reproduced here one to one, and the site's Hanken Grotesk is converted to
outlines, because GitHub serves README images as plain images: no webfont, no
CSS, no media queries, just the pixels in the file.

Generators: ``scripts/gen_assets.py`` (hero, stack, footer, icons) and
``scripts/gen_stats.py`` (the numbers card, refreshed by CI).
"""

from __future__ import annotations

import re
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT = ROOT / "scripts" / "fonts" / "hanken-grotesk-latin.woff2"
ICONS = ROOT / "scripts" / "vendor" / "simple-icons"

# --- luciotavanti.com/assets/styles.css -----------------------------------
# One near-black canvas, warm off-white ink, a single violet accent.
CANVAS = "#0b0b0a"
INK = "#e7e1d7"
INK_SOFT = "#a8a29a"
INK_FAINT = "#8f8a83"
ACCENT = "#b98cff"
ACCENT_INK = "#15081f"
# The stylesheet's rules are rgba() washes; SVG takes the colour and the alpha
# separately, so every rule here is INK at a stated opacity.
RULE = 0.14
RULE_SOFT = 0.08


def _fmt(value: float) -> str:
    """Two decimals, no trailing zeros, no scientific notation."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in {"", "-0"} else text


class Face:
    """Hanken Grotesk, instanced per weight and converted to outlines."""

    def __init__(self, path: Path = FONT) -> None:
        self.path = path
        self._instances: dict[int, tuple] = {}

    def _instance(self, weight: int) -> tuple:
        if weight not in self._instances:
            font = instantiateVariableFont(TTFont(str(self.path)), {"wght": float(weight)})
            self._instances[weight] = (
                font.getGlyphSet(),
                font.getBestCmap(),
                font["head"].unitsPerEm,
                font["hmtx"],
            )
        return self._instances[weight]

    def advance(self, text: str, size: float, weight: int = 400, tracking: float = 0.0) -> float:
        """Width in user units, kerning-free, tracking included."""
        glyphs, cmap, upem, hmtx = self._instance(weight)
        total = sum(hmtx[cmap[ord(char)]][0] for char in text)
        return total * size / upem + tracking * max(0, len(text) - 1)

    def text(
        self,
        text: str,
        *,
        size: float,
        weight: int,
        x: float,
        y: float,
        fill: str,
        tracking: float = 0.0,
        anchor: str = "start",
    ) -> str:
        """One line of type as a ``<path>`` element, baseline at ``y``."""
        glyphs, cmap, upem, hmtx = self._instance(weight)
        missing = sorted({char for char in text if ord(char) not in cmap})
        if missing:
            raise ValueError(f"{text!r}: the font has no glyph for {missing}")

        scale = size / upem
        width = self.advance(text, size, weight, tracking)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width

        pen = SVGPathPen(glyphs, ntos=_fmt)
        cursor = x
        for char in text:
            name = cmap[ord(char)]
            if char != " ":
                transform = Transform().translate(cursor, y).scale(scale, -scale)
                glyphs[name].draw(TransformPen(pen, transform))
            cursor += hmtx[name][0] * scale + tracking
        return f'<path d="{pen.getCommands()}" fill="{fill}"/>'


def icon(name: str, *, x: float, y: float, size: float, fill: str) -> str:
    """One vendored brand glyph, drawn from its 24x24 source box."""
    source = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    path = re.search(r'\sd="([^"]+)"', source)
    if path is None:
        raise ValueError(f"{name}.svg has no <path>")
    return (
        f'<g transform="translate({_fmt(x)} {_fmt(y)}) scale({_fmt(size / 24)})">'
        f'<path d="{path.group(1)}" fill="{fill}"/></g>'
    )


def document(body: str, *, width: int, height: int, title: str) -> str:
    """A standalone SVG file with a title, ready to be served as an image."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{body}</svg>\n"
    )


def write(name: str, content: str) -> None:
    target = ASSETS / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"wrote {target.relative_to(ROOT)} ({len(content)} bytes)")
