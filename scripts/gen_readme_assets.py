#!/usr/bin/env python3
"""Generate the self-hosted artwork for github.com/LucioDev404.

The profile uses the design of luciotavanti.com as of 2026-12: one variable
sans (Hanken Grotesk), the site's canvas/ink/accent tokens, and its hero
composition. No serif, no texture, no third-party widget.

Layout numbers come from the site's own CSS resolved at a 1200 px viewport, and
every run of text is measured against the embedded font: a line that would
overflow raises here instead of clipping in the README. Desktop and mobile
recompositions are separate files, selected with <picture> in the README,
because one 1200 px poster turns body text into 6 px type on a phone.

    python3 scripts/gen_readme_assets.py

Needs fonttools and assets/fonts/hanken-grotesk-latin.woff2.
"""
from __future__ import annotations

import base64
import string
from functools import cache
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SANS_FONT = ASSETS / "fonts" / "hanken-grotesk-latin.woff2"

# luciotavanti.com tokens: assets/styles.css, 2026-12.
CANVAS = "#0b0b0a"
INK = "#e7e1d7"
INK_SOFT = "#a8a29a"
INK_FAINT = "#8f8a83"
ACCENT = "#b98cff"
ACCENT_INK = "#15081f"

SANS = (
    "'Hanken Grotesk', ui-sans-serif, -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
)
MONO = (
    "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
    "'Liberation Mono', monospace"
)

TAGS = ["PHP", "MySQL", "JavaScript", "React", "Flutter", "Wazuh", "Linux", "Docker"]
STACK = [
    ("Development", ["HTML", "CSS", "JavaScript", "TypeScript", "React", "React Native", "Expo"]),
    ("Backend & data", ["PHP", "MySQL"]),
    ("Mobile", ["Flutter", "Dart"]),
    ("Systems", ["Linux", "Docker", "shell", "Git"]),
    ("Security", ["IPv4 networking", "segmentation", "exposed services", "CVE reading"]),
    ("Monitoring", ["Wazuh"]),
    ("Interface", ["type hierarchy", "palettes and contrast", "mobile UI states"]),
]


class Face:
    """Advance widths from the embedded font, so layout fits the art."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.font = TTFont(path)
        self.cmap = self.font.getBestCmap()
        self.hmtx = self.font["hmtx"]
        self.upem = self.font["head"].unitsPerEm
        self.ascent = self.font["hhea"].ascent / self.upem
        self.descent = -self.font["hhea"].descent / self.upem

    def advance(self, text: str, size: float, tracking: float = 0.0) -> float:
        units = 0
        for ch in text:
            glyph = self.cmap.get(ord(ch))
            if glyph is not None:
                units += self.hmtx[glyph][0]
        return units / self.upem * size + tracking * len(text)

    def baseline(self, top: float, line_height: float, size: float) -> float:
        """Alphabetic baseline for a CSS line box starting at `top`."""
        em = (self.ascent + self.descent) * size
        return top + (line_height - em) / 2 + self.ascent * size


FACE = Face(SANS_FONT)


def _printable_charset() -> str:
    ascii_printable = "".join(ch for ch in string.printable if ch.isprintable() and ch != " ")
    return " " + ascii_printable + "·—–©’“”…€"


# Every rebuild stamps the payload with the time it ran, so an unmodified design
# would still show up as a binary diff. Pin the stamp: a rebuild then changes the
# assets only when the artwork changes.
FONT_STAMP = 3849076000  # 2026-01-01T00:00:00Z, seconds from 1904-01-01


@cache
def embedded_font() -> bytes:
    """Subset to the glyphs the artwork can draw; fall back to the full file."""
    try:
        font = TTFont(SANS_FONT)
        from fontTools.subset import Options, Subsetter

        options = Options()
        options.flavor = "woff2"
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.notdef_outline = True
        subsetter = Subsetter(options=options)
        subsetter.populate(unicodes=[ord(ch) for ch in _printable_charset()])
        subsetter.subset(font)
        font.flavor = "woff2"
        font.recalcTimestamp = False
        font["head"].modified = FONT_STAMP
        buffer = BytesIO()
        font.save(buffer)
        return buffer.getvalue()
    except Exception:
        return SANS_FONT.read_bytes()


@cache
def font_face() -> str:
    payload = base64.b64encode(embedded_font()).decode("ascii")
    return (
        "@font-face{"
        "font-family:'Hanken Grotesk';"
        f'src:url("data:font/woff2;base64,{payload}") format("woff2");'
        "font-weight:100 900;font-style:normal;font-display:swap}"
    )


def attr(value: str) -> str:
    return '"' + escape(value, {'"': "&quot;"}) + '"'


class Doc:
    def __init__(self, width: int, height: int, title: str, description: str) -> None:
        self.width = width
        self.height = height
        self.title = title
        self.description = description
        self.parts: list[str] = []

    def add(self, markup: str) -> None:
        self.parts.append(markup)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float,
        fill: str,
        weight: int = 400,
        tracking: float | None = None,
        anchor: str | None = None,
        family: str = SANS,
    ) -> None:
        bits = [
            f'x="{x:.2f}"',
            f'y="{y:.2f}"',
            f"font-family={attr(family)}",
            f'font-size="{size:g}"',
            f'font-weight="{weight}"',
            f'fill="{fill}"',
        ]
        if tracking is not None:
            bits.append(f'letter-spacing="{tracking:g}"')
        if anchor is not None:
            bits.append(f'text-anchor="{anchor}"')
        self.add(f"<text {' '.join(bits)}>{escape(content)}</text>")

    def rule(self, x: float, y: float, width: float, opacity: float, height: float = 1) -> None:
        self.add(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
            f'fill="{INK}" fill-opacity="{opacity:g}"/>'
        )

    def render(self) -> str:
        body = "\n    ".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" '
            'aria-labelledby="art-title art-desc">\n'
            f'  <title id="art-title">{escape(self.title)}</title>\n'
            f'  <desc id="art-desc">{escape(self.description)}</desc>\n'
            "  <defs>\n"
            f"    <style>{font_face()}</style>\n"
            "  </defs>\n"
            f"  {body}\n"
            "</svg>\n"
        )


def background(width: int, height: int, *, bloom: float = 1.0) -> str:
    """The site's page washes, then the bloom at the foot of the copy."""
    w, h = width, height
    return (
        "<defs>"
        '<radialGradient id="wash-a" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.74 * w:.1f} {0.09 * h:.1f}) '
        f'scale({0.70 * w:.1f} {0.43 * h:.1f})">'
        '<stop offset="0" stop-color="#2e1452" stop-opacity=".55"/>'
        '<stop offset=".45" stop-color="#2e1452" stop-opacity=".18"/>'
        '<stop offset=".72" stop-color="#2e1452" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="wash-b" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.92 * w:.1f} {0.26 * h:.1f}) '
        f'scale({0.52 * w:.1f} {0.30 * h:.1f})">'
        '<stop offset="0" stop-color="#b98cff" stop-opacity=".1"/>'
        '<stop offset=".64" stop-color="#b98cff" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="wash-c" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.18 * w:.1f} {0.92 * h:.1f}) '
        f'scale({0.76 * w:.1f} {0.40 * h:.1f})">'
        '<stop offset="0" stop-color="#381c60" stop-opacity=".42"/>'
        '<stop offset=".48" stop-color="#381c60" stop-opacity=".12"/>'
        '<stop offset=".74" stop-color="#381c60" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="bloom" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.5 * w:.1f} {1.02 * h:.1f}) '
        f'scale({0.6 * w:.1f} {0.55 * h * bloom:.1f})">'
        '<stop offset="0" stop-color="#b98cff" stop-opacity=".2"/>'
        '<stop offset=".45" stop-color="#b98cff" stop-opacity=".06"/>'
        '<stop offset="1" stop-color="#b98cff" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="pillshade">'
        '<stop offset="0" stop-color="#000" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
        f'<rect width="{w}" height="{h}" fill="{CANVAS}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#wash-a)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#wash-b)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#wash-c)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#bloom)"/>'
    )


def masthead(doc: Doc, *, width: int, mobile: bool) -> float:
    if mobile:
        outer = 20.56
        box_w = width - outer * 2
        doc.add(
            f'<ellipse cx="{width / 2:.1f}" cy="72" rx="{box_w / 2:.1f}" ry="28" fill="url(#pillshade)"/>'
        )
        doc.add(
            f'<rect x="{outer:g}" y="11.2" width="{box_w:g}" height="54" rx="27" '
            f'fill="#111113" fill-opacity=".74" stroke="{INK}" stroke-opacity=".14"/>'
        )
        doc.add(
            f'<rect x="{outer + 22:g}" y="12.2" width="{box_w - 44:g}" height="1" '
            f'fill="{INK}" fill-opacity=".05"/>'
        )
        doc.text(outer + 21.6, 43.8, "Lucio Tavanti", size=16, fill=INK, weight=500, tracking=-0.32)
        cx, cy = width - outer - 28.2, 38.2
        doc.add(
            f'<circle cx="{cx:g}" cy="{cy:g}" r="20" fill="none" '
            f'stroke="{INK}" stroke-opacity=".14"/>'
        )
        for offset in (-5.25, 0, 5.25):
            doc.add(
                f'<rect x="{cx - 8.4:.2f}" y="{cy + offset - 0.75:.2f}" width="16.8" '
                f'height="1.5" rx=".75" fill="{INK}"/>'
            )
        return 65.2

    outer = 104.0
    box_w = 992.0
    doc.add(f'<ellipse cx="600" cy="72" rx="520" ry="28" fill="url(#pillshade)"/>')
    doc.add(
        f'<rect x="{outer:g}" y="11.2" width="{box_w:g}" height="54" rx="27" '
        f'fill="#111113" fill-opacity=".74" stroke="{INK}" stroke-opacity=".14"/>'
    )
    doc.add(
        f'<rect x="{outer + 22:g}" y="12.2" width="{box_w - 44:g}" height="1" '
        f'fill="{INK}" fill-opacity=".05"/>'
    )
    doc.text(outer + 21.6, 43.8, "Lucio Tavanti", size=16, fill=INK, weight=500, tracking=-0.32)

    items = ["Projects", "Method", "Lab", "Profile", "Contact"]
    langs = [("IT", INK_FAINT), ("EN", INK)]
    nav_size = 14.4
    nav_gap = 23.2
    lang_gap = 8.8
    nav_widths = [FACE.advance(item, nav_size) for item in items]
    lang_widths = [FACE.advance(text, 12, 0.96) + 6.4 for text, _ in langs]
    total = sum(nav_widths) + nav_gap * (len(items) - 1) + 25.6 + sum(lang_widths) + lang_gap
    start = outer + box_w - 21.6 - total
    assert start > outer + 21.6 + FACE.advance("Lucio Tavanti", 16, -0.32) + 24, "nav collides"

    cursor = start
    for item, advance in zip(items, nav_widths):
        doc.text(cursor, 43.8, item, size=nav_size, fill=INK)
        cursor += advance + nav_gap
    cursor += 25.6 - nav_gap
    for (text, fill), advance in zip(langs, lang_widths):
        doc.text(cursor + 3.2, 43.8, text, size=12, fill=fill, family=MONO, tracking=0.96)
        cursor += advance + lang_gap
    return 65.2


def wrap_items(
    items: list[str], *, size: float, max_width: float, gap: float
) -> list[list[tuple[float, str, float]]]:
    """Lay a tag set into lines: [(offset, item, width)], wrapped at max_width."""
    lines: list[list[tuple[float, str, float]]] = []
    current: list[tuple[float, str, float]] = []
    cursor = 0.0
    for item in items:
        advance = FACE.advance(item, size)
        step = gap if current else 0.0
        if current and cursor + step + advance > max_width:
            lines.append(current)
            current = []
            cursor = 0.0
            step = 0.0
        current.append((cursor + step, item, advance))
        cursor += step + advance
    if current:
        lines.append(current)
    return lines


def draw_tag_lines(
    doc: Doc,
    lines: list[list[tuple[float, str, float]]],
    *,
    x: float,
    baseline: float,
    size: float,
    line_height: float,
    fill: str = INK_SOFT,
) -> float:
    for index, line in enumerate(lines):
        y = baseline + index * line_height
        for offset, item, _ in line:
            if offset:
                doc.add(
                    f'<circle cx="{x + offset - 14.4 - 1.5:.2f}" '
                    f'cy="{y - size * 0.32:.2f}" r="1.5" fill="{fill}" fill-opacity=".45"/>'
                )
            doc.text(x + offset, y, item, size=size, fill=fill)
    return baseline + (len(lines) - 1) * line_height


def button(doc: Doc, x: float, top: float, label: str, *, primary: bool, height: float = 48) -> float:
    size = 15
    label_width = FACE.advance(label, size, -0.15)
    width = label_width + 48
    if primary:
        doc.add(
            f'<rect x="{x:g}" y="{top:g}" width="{width:.2f}" height="{height:g}" '
            f'rx="{height / 2:g}" fill="{ACCENT}"/>'
        )
        doc.text(x + 24, top + height / 2 + 5.3, label, size=size, fill=ACCENT_INK, weight=500)
    else:
        doc.add(
            f'<rect x="{x + 0.5:g}" y="{top + 0.5:g}" width="{width - 1:.2f}" height="{height - 1:g}" '
            f'rx="{(height - 1) / 2:g}" fill="none" stroke="{INK_FAINT}"/>'
        )
        doc.text(x + 24, top + height / 2 + 5.3, label, size=size, fill=INK, weight=500)
    return width


def hero(desktop: bool) -> Doc:
    width = 1200 if desktop else 430
    doc = Doc(
        width,
        0,
        "Lucio Tavanti — software development and cybersecurity, Italy",
        "Profile hero in the luciotavanti.com design: name, claim, technology tags, "
        "contact actions and small print set in Hanken Grotesk on the site canvas.",
    )
    head_height = masthead(doc, width=width, mobile=not desktop)

    if desktop:
        x = 64.0
        limit = 1200 - x * 2
        hero_top = head_height + 96.0
        kicker_baseline = FACE.baseline(hero_top, 19.8, 12)
        doc.text(x, kicker_baseline, "ITALY", size=12, fill=INK_FAINT, tracking=1.68, family=MONO)

        title_top = hero_top + 19.8 + 20.0
        title_lh = 86.4 * 0.98
        first = FACE.baseline(title_top, title_lh, 86.4)
        second = first + title_lh
        doc.text(x, first, "Software development,", size=86.4, fill=INK, weight=600, tracking=-3.024)
        doc.text(x, second, "and cybersecurity.", size=86.4, fill=ACCENT, weight=600, tracking=-3.024)
        for line in ("Software development,", "and cybersecurity."):
            assert FACE.advance(line, 86.4, -3.024) <= limit, f"h1 overflows: {line}"

        lede_top = title_top + title_lh * 2 + 25.6
        doc.text(
            x,
            FACE.baseline(lede_top, 31.232, 19.52),
            "I build software for web and mobile.",
            size=19.52,
            fill=INK_SOFT,
        )

        tags_top = lede_top + 31.232 + 36.0
        tag_lines = wrap_items(TAGS, size=14, max_width=limit, gap=31.8)
        assert len(tag_lines) == 1, "desktop tags should sit on one line"
        tags_end = draw_tag_lines(
            doc, tag_lines, x=x, baseline=FACE.baseline(tags_top, 23.1, 14), size=14, line_height=23.1
        )

        actions_top = tags_end + 23.1 + 44.0
        first_button = button(doc, x, actions_top, "Email me", primary=True)
        second_button = button(doc, x + first_button + 12, actions_top, "See the projects", primary=False)
        assert first_button + 12 + second_button <= limit, "actions overflow"

        note_top = actions_top + 48 + 30.0
        note = "Italian, English · Computer Science diploma, 2022"
        assert FACE.advance(note, 14) <= limit, "note overflows"
        doc.text(x, FACE.baseline(note_top, 23.1, 14), note, size=14, fill=INK_FAINT)
        height = int(round(note_top + 23.1 + 108))
    else:
        x = 20.56
        limit = width - x * 2
        hero_top = head_height + 56.0
        kicker_baseline = FACE.baseline(hero_top, 19.8, 12)
        doc.text(x, kicker_baseline, "ITALY", size=12, fill=INK_FAINT, tracking=1.68, family=MONO)

        title_top = hero_top + 19.8 + 20.0
        title_lh = 41.6 * 0.98
        lines = (
            ("Software", INK),
            ("development,", INK),
            ("and cybersecurity.", ACCENT),
        )
        for index, (line, fill) in enumerate(lines):
            assert FACE.advance(line, 41.6, -1.456) <= limit, f"mobile h1 overflows: {line}"
            doc.text(
                x,
                FACE.baseline(title_top + index * title_lh, title_lh, 41.6),
                line,
                size=41.6,
                fill=fill,
                weight=600,
                tracking=-1.456,
            )

        lede_top = title_top + title_lh * 3 + 25.6
        doc.text(
            x,
            FACE.baseline(lede_top, 26.88, 16.8),
            "I build software for web and mobile.",
            size=16.8,
            fill=INK_SOFT,
        )

        tags_top = lede_top + 26.88 + 28.0
        tag_lines = wrap_items(TAGS, size=14, max_width=limit, gap=31.8)
        tags_end = draw_tag_lines(
            doc, tag_lines, x=x, baseline=FACE.baseline(tags_top, 23.1, 14), size=14, line_height=23.1
        )

        actions_top = tags_end + 32.0
        first_button = button(doc, x, actions_top, "Email me", primary=True)
        ghost_width = FACE.advance("See the projects", 15, -0.15) + 48
        button(doc, x + limit - ghost_width, actions_top, "See the projects", primary=False)

        note_top = actions_top + 48 + 24.0
        note = "Italian, English · Computer Science diploma, 2022"
        assert FACE.advance(note, 14) <= limit, "mobile note overflows"
        doc.text(x, FACE.baseline(note_top, 23.1, 14), note, size=14, fill=INK_FAINT)
        height = int(round(note_top + 23.1 + 64))

    doc.height = height
    doc.parts.insert(0, background(width, height, bloom=1.0))
    return doc


def stack(desktop: bool) -> Doc:
    width = 1200 if desktop else 430
    doc = Doc(
        width,
        0,
        "Technology index: what this profile builds with",
        "Monospaced category labels and the tools, systems and security practices "
        "under each one.",
    )

    if desktop:
        x = 64.0
        limit = 1200 - x * 2
        kicker_top = 64.0
        doc.text(
            x,
            FACE.baseline(kicker_top, 19.8, 12),
            "WHAT I WORK WITH",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
        )
        doc.text(
            x + limit,
            FACE.baseline(kicker_top, 19.8, 12),
            "TECHNOLOGY",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
            anchor="end",
        )
        doc.rule(x, 100, limit, 0.14)

        y = 132.0
        label_x = x
        items_x = x + 240
        for index, (label, items) in enumerate(STACK):
            if index:
                doc.rule(x, y - 20, limit, 0.07)
            doc.text(
                label_x,
                y,
                label.upper(),
                size=11,
                fill=INK_FAINT,
                tracking=1.54,
                family=MONO,
            )
            lines = wrap_items(items, size=15, max_width=limit - 240, gap=31.8)
            for line_index, line in enumerate(lines):
                baseline = y + line_index * 24
                for offset, item, _ in line:
                    if offset:
                        doc.add(
                            f'<circle cx="{items_x + offset - 14.4 - 1.5:.2f}" '
                            f'cy="{baseline - 15 * 0.32:.2f}" r="1.5" '
                            f'fill="{INK_SOFT}" fill-opacity=".45"/>'
                        )
                    doc.text(items_x + offset, baseline, item, size=15, fill=INK_SOFT)
            y += 30 + (len(lines) - 1) * 24 + 22
        doc.height = int(round(y + 40))
    else:
        x = 20.56
        limit = width - x * 2
        doc.text(
            x,
            FACE.baseline(56.0, 19.8, 12),
            "WHAT I WORK WITH",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
        )
        doc.rule(x, 92, limit, 0.14)

        y = 132.0
        for index, (label, items) in enumerate(STACK):
            if index:
                doc.rule(x, y - 24, limit, 0.07)
            doc.text(
                x,
                y,
                label.upper(),
                size=11,
                fill=INK_FAINT,
                tracking=1.54,
                family=MONO,
            )
            lines = wrap_items(items, size=14, max_width=limit, gap=31.8)
            for line_index, line in enumerate(lines):
                baseline = y + 26 + line_index * 22
                for offset, item, _ in line:
                    if offset:
                        doc.add(
                            f'<circle cx="{x + offset - 14.4 - 1.5:.2f}" '
                            f'cy="{baseline - 14 * 0.32:.2f}" r="1.5" '
                            f'fill="{INK_SOFT}" fill-opacity=".45"/>'
                        )
                    doc.text(x + offset, baseline, item, size=14, fill=INK_SOFT)
            y += 26 + len(lines) * 22 + 24
        doc.height = int(round(y + 32))

    doc.parts.insert(0, background(width, doc.height, bloom=0.8))
    return doc


def closing_background(width: int, height: int) -> str:
    """The colophon band: canvas, then one bloom rising from its bottom edge."""
    w, h = width, height
    return (
        "<defs>"
        '<radialGradient id="closing-bloom" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.5 * w:.1f} {1.22 * h:.1f}) '
        f'scale({0.58 * w:.1f} {1.05 * h:.1f})">'
        '<stop offset="0" stop-color="#b98cff" stop-opacity=".17"/>'
        '<stop offset=".46" stop-color="#b98cff" stop-opacity=".05"/>'
        '<stop offset="1" stop-color="#b98cff" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="closing-wash" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({0.16 * w:.1f} {0.02 * h:.1f}) '
        f'scale({0.66 * w:.1f} {0.62 * h:.1f})">'
        '<stop offset="0" stop-color="#2e1452" stop-opacity=".34"/>'
        '<stop offset=".52" stop-color="#2e1452" stop-opacity=".1"/>'
        '<stop offset=".78" stop-color="#2e1452" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
        f'<rect width="{w}" height="{h}" fill="{CANVAS}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#closing-wash)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#closing-bloom)"/>'
    )


def fit_size(text: str, *, max_width: float, tracking_em: float, cap: float) -> float:
    """Largest size at which `text` fits `max_width`, capped at `cap`.

    Advance scales linearly with the size for a fixed em tracking, so one
    measurement at 100 px gives the exact size instead of a guessed one.
    """
    bare = text.replace(".", "")  # the accent period is drawn separately
    per_100 = FACE.advance(bare, 100.0, tracking_em * 100.0)
    return min(cap, max_width / per_100 * 100.0)


def footer(desktop: bool) -> Doc:
    """The closing band: the site's footer, typeset as a colophon."""
    width = 1200 if desktop else 430
    doc = Doc(
        width,
        0,
        "luciotavanti.com — © 2026 Lucio Tavanti, Italy",
        "Profile colophon in the luciotavanti.com design: the domain set as the "
        "wordmark, with the contact addresses, the GitHub profile and the copyright "
        "line in Hanken Grotesk on the site canvas.",
    )

    if desktop:
        x = 64.0
        limit = 1200 - x * 2
        doc.text(
            x,
            FACE.baseline(64.0, 19.8, 12),
            "COLOPHON",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
        )
        doc.text(
            x + limit,
            FACE.baseline(64.0, 19.8, 12),
            "ITALY",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
            anchor="end",
        )
        doc.rule(x, 100, limit, 0.14)

        contact = "INFO@LUCIOTAVANTI.COM"
        contact_size = 12
        contact_tracking = 1.68
        contact_width = FACE.advance(contact, contact_size, contact_tracking)

        wordmark = "luciotavanti.com"
        wordmark_tracking_em = -0.035
        size = fit_size(
            wordmark,
            max_width=limit - contact_width - 72.0,
            tracking_em=wordmark_tracking_em,
            cap=104.0,
        )
        baseline = 100 + 44.0 + size * 0.74
        tracking = wordmark_tracking_em * size
        doc.text(
            x,
            baseline,
            wordmark,
            size=size,
            fill=INK,
            weight=600,
            tracking=tracking,
        )
        period_advance = FACE.advance(wordmark, size, tracking)
        doc.text(
            x + period_advance,
            baseline,
            ".",
            size=size,
            fill=ACCENT,
            weight=600,
            tracking=tracking,
        )

        doc.text(
            x + limit,
            baseline,
            contact,
            size=contact_size,
            fill=INK_FAINT,
            tracking=contact_tracking,
            family=MONO,
            anchor="end",
        )

        legal = "© 2026 LUCIO TAVANTI"
        source = "GITHUB.COM/LUCIODEV404"
        legal_size = 11
        legal_tracking = 1.54
        legal_baseline = baseline + 52.0
        doc.text(
            x,
            legal_baseline,
            legal,
            size=legal_size,
            fill=INK_FAINT,
            tracking=legal_tracking,
            family=MONO,
        )
        doc.text(
            x + limit,
            legal_baseline,
            source,
            size=legal_size,
            fill=INK_FAINT,
            tracking=legal_tracking,
            family=MONO,
            anchor="end",
        )
        doc.rule(x, legal_baseline + 26, limit, 0.07)
        doc.height = int(round(legal_baseline + 26 + 44))
    else:
        x = 20.56
        limit = width - x * 2
        doc.text(
            x,
            FACE.baseline(48.0, 19.8, 12),
            "COLOPHON",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
        )
        doc.text(
            x + limit,
            FACE.baseline(48.0, 19.8, 12),
            "ITALY",
            size=12,
            fill=INK_FAINT,
            tracking=1.68,
            family=MONO,
            anchor="end",
        )
        doc.rule(x, 84, limit, 0.14)

        wordmark = "luciotavanti.com"
        wordmark_tracking_em = -0.035
        size = fit_size(
            wordmark,
            max_width=limit,
            tracking_em=wordmark_tracking_em,
            cap=44.0,
        )
        baseline = 84 + 30.0 + size * 0.74
        tracking = wordmark_tracking_em * size
        doc.text(
            x,
            baseline,
            wordmark,
            size=size,
            fill=INK,
            weight=600,
            tracking=tracking,
        )
        doc.text(
            x + FACE.advance(wordmark, size, tracking),
            baseline,
            ".",
            size=size,
            fill=ACCENT,
            weight=600,
            tracking=tracking,
        )

        y = baseline + 44.0
        for line in ("INFO@LUCIOTAVANTI.COM", "GITHUB.COM/LUCIODEV404", "© 2026 LUCIO TAVANTI"):
            assert FACE.advance(line, 11, 1.54) <= limit, f"mobile colophon overflows: {line}"
            doc.text(x, y, line, size=11, fill=INK_FAINT, tracking=1.54, family=MONO)
            y += 22.0
        doc.rule(x, y - 12.0, limit, 0.07)
        doc.height = int(round(y + 32))

    doc.parts.insert(0, closing_background(width, doc.height))
    return doc


def main() -> None:
    artifacts = {
        "hero.svg": hero(desktop=True),
        "hero-mobile.svg": hero(desktop=False),
        "stack.svg": stack(desktop=True),
        "stack-mobile.svg": stack(desktop=False),
        "footer.svg": footer(desktop=True),
        "footer-mobile.svg": footer(desktop=False),
    }
    for name, doc in artifacts.items():
        target = ASSETS / name
        target.write_text(doc.render(), encoding="utf-8")
        print(f"{name}: {target.stat().st_size:,} bytes, {doc.width}×{doc.height}")


if __name__ == "__main__":
    main()
