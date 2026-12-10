#!/usr/bin/env python3
"""Regenerate ``assets/stats.svg`` with live numbers from the GitHub API.

Runs in GitHub Actions (``GITHUB_TOKEN`` in the environment), or locally:

    GITHUB_TOKEN=ghp_... python scripts/gen_stats.py

The card is drawn with the same kit as the rest of the artwork, so the numbers
land in the site's type and the site's palette.
"""

from __future__ import annotations

import json
import os
import urllib.request

import readme_art as art

USER = "LucioDev404"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": f"{USER}-profile-stats",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def get(url: str):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


user = get(f"https://api.github.com/users/{USER}")
repos = user["public_repos"]
followers = user["followers"]

try:
    commits = get(f"https://api.github.com/search/commits?q=author:{USER}+is:public&per_page=1")["total_count"]
except Exception:  # the search API is the one call that regularly refuses
    commits = 0

stars = 0
page = 1
while True:
    batch = get(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
    stars += sum(repo["stargazers_count"] for repo in batch if not repo["fork"])
    if len(batch) < 100:
        break
    page += 1

face = art.Face()

WIDTH, HEIGHT = 880, 176
MARGIN = 56
CELL = (WIDTH - 2 * MARGIN) / 4

cells = [
    (f"{commits}+" if commits else "0", "PUBLIC COMMITS"),
    (str(repos), "PUBLIC REPOS"),
    (str(stars), "STARS EARNED"),
    (str(followers), "FOLLOWERS"),
]

body = [
    f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="18" fill="{art.CANVAS}"/>',
    '<defs>'
    '<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{art.ACCENT}" stop-opacity="0"/>'
    f'<stop offset="0.5" stop-color="{art.ACCENT}" stop-opacity="0.55"/>'
    f'<stop offset="1" stop-color="{art.ACCENT}" stop-opacity="0"/>'
    "</linearGradient>"
    "</defs>",
    f'<rect x="1" y="1" width="{WIDTH - 2}" height="2" fill="url(#edge)"/>',
]

for index, (value, label) in enumerate(cells):
    cx = MARGIN + CELL / 2 + index * CELL
    body.append(face.text(value, size=40, weight=600, x=cx, y=92, fill=art.INK, anchor="middle"))
    body.append(face.text(label, size=10, weight=600, x=cx, y=124, fill=art.INK_FAINT,
                          tracking=2.2, anchor="middle"))
    if index:
        body.append(f'<rect x="{MARGIN + index * CELL}" y="44" width="1" height="88" '
                    f'fill="{art.INK}" fill-opacity="{art.RULE_SOFT}"/>')

body.append(f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="18" fill="none" '
            f'stroke="{art.INK}" stroke-opacity="{art.RULE}"/>')

art.write("stats.svg", art.document("".join(body), width=WIDTH, height=HEIGHT,
                                    title="GitHub stats: commits, repositories, stars, followers"))
print(f"stats.svg regenerated: commits={commits} repos={repos} stars={stars} followers={followers}")
