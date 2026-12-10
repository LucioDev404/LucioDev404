#!/usr/bin/env python3
"""Generate the profile artwork: hero, stack, footer and the social icons.

The design is luciotavanti.com's, redrawn for the strip of a README: the same
palette, the same type, and the same composition as the site's hero. Run from
the repository root:

    python scripts/gen_assets.py

Every glyph is vectorised (see ``readme_art``), so the artwork renders the same
on any machine, with or without Hanken Grotesk installed.
"""

from __future__ import annotations

import readme_art as art

WIDTH = 880
MARGIN = 56

face = art.Face()


# --- hero -----------------------------------------------------------------
def hero() -> None:
    defs = (
        "<defs>"
        '<clipPath id="card"><rect x="0.5" y="0.5" width="879" height="419" rx="18"/></clipPath>'
        '<radialGradient id="bloom">'
        f'<stop offset="0" stop-color="{art.ACCENT}" stop-opacity="0.22"/>'
        f'<stop offset="0.55" stop-color="{art.ACCENT}" stop-opacity="0.06"/>'
        f'<stop offset="1" stop-color="{art.ACCENT}" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
    )
    body = [
        '<rect x="0.5" y="0.5" width="879" height="419" rx="18" fill="' + art.CANVAS + '"/>',
        '<g clip-path="url(#card)">'
        '<ellipse cx="440" cy="430" rx="500" ry="210" fill="url(#bloom)"/>'
        "</g>",
    ]

    kicker = dict(size=11, weight=600, tracking=3.4, fill=art.INK_FAINT)
    body.append(face.text("LUCIO TAVANTI", x=MARGIN, y=62, **kicker))
    body.append(face.text("ITALY", x=WIDTH - MARGIN, y=62, anchor="end", **kicker))

    body.append(face.text("Software development,", size=48, weight=600, x=MARGIN, y=152,
                          fill=art.INK, tracking=-0.9))
    body.append(face.text("and cybersecurity.", size=48, weight=600, x=MARGIN, y=216,
                          fill=art.ACCENT, tracking=-0.9))
    body.append(face.text("I build software for web and mobile.", size=18, weight=400,
                          x=MARGIN, y=268, fill=art.INK_SOFT))

    x = MARGIN
    for label, primary in (("Email me", True), ("See the projects", False)):
        label_width = face.advance(label, 15, 600 if primary else 500)
        width = round(label_width + 56)
        if primary:
            body.append(f'<rect x="{x}" y="304" width="{width}" height="48" rx="24" fill="{art.ACCENT}"/>')
        else:
            body.append(
                f'<rect x="{x + 0.5}" y="304.5" width="{width - 1}" height="47" rx="23.5" '
                f'fill="none" stroke="{art.INK}" stroke-opacity="0.32"/>'
            )
        body.append(
            face.text(label, size=15, weight=600 if primary else 500, x=x + width / 2, y=334,
                      fill=art.ACCENT_INK if primary else art.INK, anchor="middle")
        )
        x += width + 12

    body.append(face.text("Italian, English · Computer Science diploma, 2022", size=12, weight=400,
                          x=MARGIN, y=396, fill=art.INK_FAINT))
    body.append(
        f'<rect x="0.5" y="0.5" width="879" height="419" rx="18" fill="none" '
        f'stroke="{art.INK}" stroke-opacity="{art.RULE}"/>'
    )

    art.write("hero.svg", art.document(defs + "".join(body), width=WIDTH, height=420,
                                       title="Lucio Tavanti — software development and cybersecurity"))


# --- stack ----------------------------------------------------------------
TECH = [
    ("python", "Python"), ("javascript", "JavaScript"), ("php", "PHP"),
    ("react", "React"), ("html5", "HTML5"), ("css", "CSS"),
    ("mysql", "MySQL"), ("docker", "Docker"), ("linux", "Linux"),
    ("gnubash", "Bash"), ("git", "Git"), ("arduino", "Arduino"),
]


def stack() -> None:
    body = []
    for index, (name, label) in enumerate(TECH):
        column, row = index % 6, index // 6
        cx = MARGIN + 64 + column * 128
        top = 34 + row * 108
        body.append(art.icon(name, x=cx - 16, y=top, size=32, fill=art.INK_SOFT))
        body.append(face.text(label, size=11, weight=500, x=cx, y=top + 58,
                              fill=art.INK_FAINT, tracking=1.1, anchor="middle"))
    art.write("stack.svg", art.document("".join(body), width=WIDTH, height=250,
                                        title="Stack: " + ", ".join(label for _, label in TECH)))


# --- footer ---------------------------------------------------------------
def footer() -> None:
    body = [
        f'<rect x="0" y="0.5" width="{WIDTH}" height="1" fill="{art.INK}" fill-opacity="{art.RULE}"/>',
        face.text("© 2026 Lucio Tavanti", size=12, weight=500, x=MARGIN, y=62, fill=art.INK_FAINT),
        face.text("github.com/LucioDev404", size=12, weight=400, x=WIDTH / 2, y=62,
                  fill=art.INK_FAINT, anchor="middle"),
        face.text("luciotavanti.com", size=12, weight=500, x=WIDTH - MARGIN, y=62,
                  fill=art.ACCENT, anchor="end"),
    ]
    art.write("footer.svg", art.document("".join(body), width=WIDTH, height=112,
                                         title="© 2026 Lucio Tavanti · luciotavanti.com"))


# --- social icons ---------------------------------------------------------
ENVELOPE = (
    "M4.5 4h15A2.5 2.5 0 0 1 22 6.5v11A2.5 2.5 0 0 1 19.5 20h-15A2.5 2.5 0 0 1 2 17.5v-11"
    "A2.5 2.5 0 0 1 4.5 4zm0 2a.5.5 0 0 0-.5.5v.35l7.4 4.7a1 1 0 0 0 1.2 0L20 6.85V6.5a.5.5 0 0 0-.5-.5z"
    "M20 9.3l-7.4 4.7a1 1 0 0 1-1.2 0L4 9.3v8.2c0 .3.2.5.5.5h15c.3 0 .5-.2.5-.5z"
)


def socials() -> None:
    for name in ("github", "linkedin"):
        glyph = art.icon(name, x=0, y=0, size=24, fill=art.INK_SOFT)
        art.write(f"icons/{name}.svg", art.document(glyph, width=24, height=24, title=name.title()))
    envelope = f'<path d="{ENVELOPE}" fill="{art.INK_SOFT}" fill-rule="evenodd"/>'
    art.write("icons/mail.svg", art.document(envelope, width=24, height=24, title="Email"))


if __name__ == "__main__":
    hero()
    stack()
    footer()
    socials()
