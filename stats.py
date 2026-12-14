"""Refresh the profile from GitHub's contribution calendar and public repositories."""

from collections import Counter
import json
import re
from urllib.request import urlopen
from pathlib import Path

with urlopen(
    "https://github.com/users/amitamit10/contributions", timeout=30
) as response:
    calendar = response.read().decode()
levels = re.findall(r'<td[^>]+data-date="[^"]+"[^>]+data-level="(\d)"', calendar)
if not 365 <= len(levels) <= 367:
    raise ValueError("Incomplete public calendar")
total = int(
    re.search(r"([0-9,]+)\s+contributions?\s+in the last year", calendar)
    .group(1)
    .replace(",", "")
)
active = sum(level != "0" for level in levels)
# Use only public metadata. Paginate instead of truncating at 100 repos.
projects = []
repos = 0
page = 1
while True:
    url = f"https://api.github.com/users/amitamit10/repos?type=owner&per_page=100&page={page}"
    with urlopen(url, timeout=30) as response:
        batch = json.load(response)
    repos += len(batch)
    projects.extend(
        r
        for r in batch
        if not r["private"]
        and not r["fork"]
        and not r["archived"]
        and r["name"] != "amitamit10"
        and r["size"]
    )
    if len(batch) < 100:
        break
    page += 1

projects.sort(key=lambda r: r["pushed_at"] or "", reverse=True)
languages = Counter(r["language"] for r in projects if r["language"])
stack = [name for name, _ in languages.most_common(3)]
tools = [
    "GTK 4",
    "FastAPI",
    "WebSocket",
    "Next.js",
    "MCP",
    "React",
    "Vue",
    "Django",
    "Docker",
    "Flutter",
]
for project in projects:
    metadata = " ".join([project["description"] or "", *project["topics"]])
    for tool in tools:
        if tool not in stack and re.search(
            r"\b" + re.escape(tool) + r"s?\b", metadata, re.I
        ):
            stack.append(tool)
recent = [
    r["name"]
    for r in projects
    if r["description"]
    and r["pushed_at"]
    and not re.fullmatch(r"(test|demo)[-_]?\d*", r["name"], re.I)
][:3]
links = " · ".join(f"[{name}](https://github.com/amitamit10/{name})" for name in recent)
if not stack or not links:
    raise ValueError("Missing public repository data")

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="126" viewBox="0 0 900 126">',
    '<rect width="900" height="126" fill="#111530"/>',
    '<path d="M330 28v70M600 28v70" stroke="#37395c" stroke-width="2"/>',
]
for x, number, label, color in [
    (165, total, "Contributions · 1 year", "#85f5df"),
    (465, active, "Active days · 1 year", "#c2b1ff"),
    (750, repos, "Public repos", "#ffc499"),
]:
    svg.append(
        f'<g text-anchor="middle" font-family="DejaVu Sans, sans-serif"><text x="{x}" y="61" fill="{color}" font-size="45" font-weight="bold">{number:,}</text><text x="{x}" y="97" fill="#edf0ff" font-size="22">{label}</text></g>'
    )
svg.append("</svg>")
Path("stats.svg").write_text("\n".join(svg) + "\n")
Path("README.md").write_text(f"""<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="skyline.png">
  <img src="skyline.gif" alt="Hey, I’m Amit. AI tools, desktop apps, and robotics." width="100%">
</picture>

![{total:,} contributions over {active} active days in the last year · {repos} public repos](stats.svg)

**Tech stack** &nbsp; {" · ".join(stack[:6])}

**Recent pushes** &nbsp; {links}
""")
