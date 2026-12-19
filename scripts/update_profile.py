#!/usr/bin/env python3
"""Generate Gustavo's animated GitHub profile SVG cards.

The generated SVGs use only embedded CSS/SMIL animation, so they work as
images in a GitHub README without JavaScript or an external image service.
Run with --offline-sample to regenerate the initial cards without network.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

THEMES = {
    "dark": {
        "bg": "#07110b",
        "panel": "#0b1a10",
        "panel2": "#102419",
        "border": "#1f5132",
        "grid": "#12351f",
        "text": "#e8fff0",
        "muted": "#9fc7aa",
        "accent": "#39ff88",
        "accent2": "#00d084",
        "warn": "#d7ff5f",
        "empty": "#14291a",
    },
    "light": {
        "bg": "#f2fff6",
        "panel": "#ffffff",
        "panel2": "#e7f8ec",
        "border": "#9ed8ae",
        "grid": "#ccebd5",
        "text": "#102419",
        "muted": "#52705c",
        "accent": "#008f4c",
        "accent2": "#00a86b",
        "warn": "#6b8e00",
        "empty": "#dcefe2",
    },
}

LANG_COLORS = {
    "Python": "#3776ab",
    "HTML": "#e34c26",
    "CSS": "#1572b6",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "SQL": "#4479a1",
    "Shell": "#89e051",
    "Jupyter Notebook": "#da5b0b",
}


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def wrap_text(text: str, width: int, max_lines: int) -> list[str]:
    words = (text or "").split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    if len(lines) == max_lines and len(" ".join(lines)) < len(text or ""):
        lines[-1] = lines[-1].rstrip(".") + "..."
    return lines or [""]


def svg_open(width: int, height: int, title: str, theme: dict[str, str]) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title>
<desc id="desc">Animated GitHub profile card for Gustavo Diaciunas</desc>
<defs>
  <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse">
    <path d="M36 0H0V36" fill="none" stroke="{theme['grid']}" stroke-width="1"/>
  </pattern>
  <linearGradient id="glow" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{theme['accent']}" stop-opacity=".28"/>
    <stop offset=".55" stop-color="{theme['accent']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{theme['warn']}" stop-opacity=".16"/>
  </linearGradient>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .sans {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    .fade {{ opacity: 0; animation: fade .8s ease forwards; }}
    .d1 {{ animation-delay: .12s; }} .d2 {{ animation-delay: .24s; }}
    .d3 {{ animation-delay: .36s; }} .d4 {{ animation-delay: .48s; }}
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    .scan {{ animation: scan 5.5s ease-in-out infinite alternate; }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-origin: center; }}
    .bar {{ transform-origin: left center; animation: grow 1.15s ease-out both; }}
    @keyframes fade {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes blink {{ 0%, 48% {{ opacity: 1; }} 49%, 100% {{ opacity: 0; }} }}
    @keyframes scan {{ from {{ transform: translateX(-180px); opacity: .08; }} to {{ transform: translateX(1180px); opacity: .28; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: .45; }} 50% {{ opacity: 1; }} }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  </style>
</defs>
<rect width="{width}" height="{height}" rx="24" fill="{theme['bg']}"/>
<rect width="{width}" height="{height}" rx="24" fill="url(#grid)"/>
<rect width="{width}" height="{height}" rx="24" fill="url(#glow)"/>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="23" fill="none" stroke="{theme['border']}" stroke-width="2"/>
'''


def terminal_dots(x: int, y: int, theme: dict[str, str]) -> str:
    return "".join(
        f'<circle cx="{x + i * 24}" cy="{y}" r="6" fill="{color}"/>'
        for i, color in enumerate(["#ff5f57", "#febc2e", theme["accent"]])
    )


def header_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    dots = []
    positions = [
        (905, 72), (955, 118), (1010, 76), (1062, 132), (1118, 82),
        (930, 190), (990, 225), (1055, 196), (1125, 238), (870, 262),
        (1015, 292), (1090, 300),
    ]
    for i, (x, y) in enumerate(positions):
        dots.append(
            f'<circle class="pulse" cx="{x}" cy="{y}" r="{3 + i % 3}" fill="{t["accent"]}" opacity=".7">'
            f'<animate attributeName="cy" values="{y};{y - 10};{y}" dur="{3 + i % 4}s" repeatCount="indefinite"/></circle>'
        )
    return f'''{svg_open(1200, 360, "Gustavo Diaciunas", t)}
<rect class="scan" x="0" y="0" width="120" height="360" fill="{t['accent']}" opacity=".12"/>
{terminal_dots(48, 48, t)}
<text class="mono fade" x="128" y="55" font-size="19" fill="{t['muted']}">~/gust-diac</text>
<text class="mono fade d1" x="56" y="112" font-size="24" fill="{t['accent']}">$ whoami</text>
<text class="sans fade d2" x="54" y="184" font-size="66" font-weight="800" fill="{t['text']}">Gustavo Diaciunas</text>
<text class="mono fade d3" x="58" y="232" font-size="25" fill="{t['muted']}">data · automation · software · SAP</text>
<text class="mono fade d4" x="58" y="286" font-size="20" fill="{t['text']}">Systems Analysis and Development @ UMC</text>
<text class="mono fade d4" x="58" y="320" font-size="19" fill="{t['muted']}">Suzano, São Paulo, Brazil · English C1</text>
<rect class="blink" x="552" y="264" width="13" height="26" fill="{t['accent']}"/>
{''.join(dots)}
<text class="mono" x="900" y="330" font-size="18" fill="{t['muted']}">@gust-diac</text>
</svg>
'''


def about_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    cards = [
        ("DATA + AUTOMATION", "Power BI, DAX,", "Power Automate"),
        ("SOFTWARE", "Python, Django,", "SQL and SQLite"),
        ("PROCESS + SAP", "SAP IS-U and", "customer operations"),
    ]
    body = []
    for i, (title, line1, line2) in enumerate(cards):
        x = 48 + i * 376
        body.append(f'''
<g class="fade d{i + 1}">
  <rect x="{x}" y="104" width="336" height="138" rx="18" fill="{t['panel']}" stroke="{t['border']}"/>
  <circle cx="{x + 34}" cy="140" r="8" fill="{t['accent']}"/>
  <text class="mono" x="{x + 56}" y="148" font-size="19" font-weight="700" fill="{t['text']}">{title}</text>
  <text class="sans" x="{x + 32}" y="190" font-size="22" fill="{t['muted']}">{line1}</text>
  <text class="sans" x="{x + 32}" y="220" font-size="22" fill="{t['muted']}">{line2}</text>
</g>''')
    return f'''{svg_open(1200, 300, "About Gustavo Diaciunas", t)}
<text class="mono fade" x="48" y="58" font-size="22" fill="{t['accent']}">$ cat focus.txt</text>
<text class="sans fade d1" x="48" y="92" font-size="25" font-weight="700" fill="{t['text']}">Understand the structure. Improve the process. Turn analysis into action.</text>
{''.join(body)}
</svg>
'''


def stats_svg(theme_name: str, data: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    stats = [
        ("Repositories", data.get("public_repos", 0)),
        ("Followers", data.get("followers", 0)),
        ("Following", data.get("following", 0)),
        ("Stars earned", data.get("stars", 0)),
    ]
    rows = []
    for i, (label, value) in enumerate(stats):
        y = 92 + i * 42
        rows.append(f'''
<g class="fade d{i + 1}">
  <circle cx="54" cy="{y - 7}" r="5" fill="{t['accent']}"/>
  <text class="sans" x="76" y="{y}" font-size="21" fill="{t['muted']}">{label}</text>
  <text class="mono" x="520" y="{y}" text-anchor="end" font-size="24" font-weight="700" fill="{t['text']}">{value}</text>
</g>''')
    return f'''{svg_open(590, 280, "GitHub stats", t)}
<text class="mono fade" x="42" y="52" font-size="22" font-weight="700" fill="{t['accent']}">$ github --stats</text>
{''.join(rows)}
</svg>
'''


def languages_svg(theme_name: str, languages: list[tuple[str, float]]) -> str:
    t = THEMES[theme_name]
    rows = []
    for i, (name, pct) in enumerate(languages[:5]):
        y = 88 + i * 38
        width = max(8, int(330 * pct / 100))
        color = LANG_COLORS.get(name, t["accent2"])
        rows.append(f'''
<g class="fade d{i + 1}">
  <circle cx="52" cy="{y - 7}" r="7" fill="{color}"/>
  <text class="sans" x="72" y="{y}" font-size="19" fill="{t['text']}">{esc(name)}</text>
  <rect x="205" y="{y - 16}" width="330" height="12" rx="6" fill="{t['empty']}"/>
  <rect class="bar" x="205" y="{y - 16}" width="{width}" height="12" rx="6" fill="{color}"/>
  <text class="mono" x="552" y="{y}" text-anchor="end" font-size="17" fill="{t['muted']}">{pct:.1f}%</text>
</g>''')
    if not rows:
        rows.append(f'<text class="sans" x="42" y="130" font-size="20" fill="{t["muted"]}">Language data will appear after the first update.</text>')
    return f'''{svg_open(590, 280, "Most used languages", t)}
<text class="mono fade" x="42" y="52" font-size="22" font-weight="700" fill="{t['accent']}">$ github --languages</text>
{''.join(rows)}
</svg>
'''


def projects_svg(theme_name: str, projects: list[dict[str, Any]]) -> str:
    t = THEMES[theme_name]
    cards = []
    for i, project in enumerate(projects[:4]):
        x = 48 + (i % 2) * 560
        y = 92 + (i // 2) * 196
        name = project.get("name", "project")
        desc_lines = wrap_text(project.get("description") or "Project in development.", 48, 3)
        language = project.get("language") or "Code"
        stars = project.get("stargazers_count", 0)
        updated = str(project.get("updated_at", ""))[:10]
        desc = "".join(
            f'<text class="sans" x="{x + 30}" y="{y + 82 + j * 27}" font-size="19" fill="{t["muted"]}">{esc(line)}</text>'
            for j, line in enumerate(desc_lines)
        )
        cards.append(f'''
<g class="fade d{i + 1}">
  <rect x="{x}" y="{y}" width="520" height="168" rx="20" fill="{t['panel']}" stroke="{t['border']}"/>
  <text class="mono" x="{x + 30}" y="{y + 45}" font-size="24" font-weight="700" fill="{t['text']}">{esc(name)}</text>
  {desc}
  <circle cx="{x + 38}" cy="{y + 140}" r="7" fill="{LANG_COLORS.get(language, t['accent2'])}"/>
  <text class="sans" x="{x + 56}" y="{y + 147}" font-size="18" fill="{t['muted']}">{esc(language)}</text>
  <text class="mono" x="{x + 490}" y="{y + 147}" text-anchor="end" font-size="17" fill="{t['muted']}">★ {stars} · {esc(updated)}</text>
</g>''')
    return f'''{svg_open(1200, 520, "Featured projects", t)}
<text class="mono fade" x="48" y="58" font-size="24" font-weight="700" fill="{t['accent']}">$ ls ./projects</text>
{''.join(cards)}
</svg>
'''


def contribution_level(count: int) -> int:
    if count <= 0:
        return 0
    if count == 1:
        return 1
    if count <= 3:
        return 2
    if count <= 6:
        return 3
    return 4


def contributions_svg(theme_name: str, days: list[dict[str, Any]], total: int) -> str:
    t = THEMES[theme_name]
    colors = [t["empty"], "#14532d", "#15803d", "#22c55e", t["accent"]]
    if theme_name == "light":
        colors = [t["empty"], "#bbf7d0", "#86efac", "#22c55e", "#15803d"]
    cells = []
    # GitHub calendars are week columns with Sunday at the top. The supplied
    # list is chronological; align the first day to its weekday row.
    if days:
        first = date.fromisoformat(days[0]["date"])
        offset = (first.weekday() + 1) % 7
    else:
        offset = 0
    for i, day in enumerate(days[-371:]):
        pos = i + offset
        col, row = divmod(pos, 7)
        x = 54 + col * 20
        y = 104 + row * 20
        count = int(day.get("count", 0))
        cells.append(
            f'<rect x="{x}" y="{y}" width="15" height="15" rx="4" fill="{colors[contribution_level(count)]}">'
            f'<title>{esc(day.get("date", ""))}: {count} contributions</title></rect>'
        )
    legend = "".join(
        f'<rect x="{930 + i * 24}" y="276" width="16" height="16" rx="4" fill="{color}"/>'
        for i, color in enumerate(colors)
    )
    return f'''{svg_open(1200, 330, "Contribution graph", t)}
<text class="mono fade" x="48" y="56" font-size="23" font-weight="700" fill="{t['accent']}">$ git log --activity</text>
<text class="sans fade d1" x="48" y="88" font-size="20" fill="{t['muted']}">{total} contributions in the last year</text>
{''.join(cells)}
<text class="sans" x="875" y="290" font-size="16" fill="{t['muted']}">Less</text>
{legend}
<text class="sans" x="1062" y="290" font-size="16" fill="{t['muted']}">More</text>
</svg>
'''


def footer_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''{svg_open(1200, 150, "Git footer", t)}
{terminal_dots(48, 48, t)}
<text class="mono fade" x="56" y="104" font-size="24" fill="{t['accent']}">$ git push origin main</text>
<text class="mono fade d2" x="470" y="104" font-size="22" fill="{t['muted']}">Everything up-to-date</text>
<rect class="blink" x="760" y="82" width="12" height="25" fill="{t['accent']}"/>
<text class="mono" x="930" y="104" font-size="19" fill="{t['muted']}">built without GitSkins</text>
</svg>
'''


def request_json(url: str, token: str | None = None, payload: dict[str, Any] | None = None) -> Any:
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "gust-diac-profile-readme-generator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_github(username: str, token: str | None) -> tuple[dict[str, Any], list[tuple[str, float]], list[dict[str, Any]], list[dict[str, Any]], int]:
    user = request_json(f"https://api.github.com/users/{username}", token)
    repos = request_json(
        f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated&type=owner",
        token,
    )
    repos = [repo for repo in repos if not repo.get("fork")]
    user["stars"] = sum(int(repo.get("stargazers_count", 0)) for repo in repos)

    language_bytes: Counter[str] = Counter()
    for repo in repos:
        try:
            languages = request_json(repo["languages_url"], token)
        except (urllib.error.URLError, KeyError, json.JSONDecodeError):
            continue
        for language, amount in languages.items():
            language_bytes[language] += int(amount)
    total_bytes = sum(language_bytes.values()) or 1
    languages = [
        (name, amount * 100 / total_bytes)
        for name, amount in language_bytes.most_common(5)
    ]

    preferred = ["diacdev_portfolio", "sistema-lanchonete", "HR-Enrollment-Analytics"]
    by_name = {repo["name"]: repo for repo in repos}
    projects = [by_name[name] for name in preferred if name in by_name]
    for repo in repos:
        if repo not in projects and repo["name"] != username:
            projects.append(repo)
        if len(projects) >= 4:
            break
    if not any(project["name"].lower() == "financial manager" for project in projects):
        projects = projects[:3] + [{
            "name": "Financial Manager",
            "description": "Personal finance web app in development with Django, Python and SQLite.",
            "language": "Python",
            "stargazers_count": 0,
            "updated_at": "in development",
        }]

    days: list[dict[str, Any]] = []
    total_contributions = 0
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        try:
            result = request_json(
                "https://api.github.com/graphql",
                token,
                {"query": query, "variables": {"login": username}},
            )
            calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            total_contributions = int(calendar["totalContributions"])
            for week in calendar["weeks"]:
                for day in week["contributionDays"]:
                    days.append({"date": day["date"], "count": day["contributionCount"]})
        except (urllib.error.URLError, KeyError, TypeError, json.JSONDecodeError) as exc:
            print(f"Warning: contribution calendar unavailable: {exc}", file=sys.stderr)

    return user, languages, projects, days, total_contributions


def sample_data() -> tuple[dict[str, Any], list[tuple[str, float]], list[dict[str, Any]], list[dict[str, Any]], int]:
    user = {"public_repos": 4, "followers": 0, "following": 0, "stars": 0}
    languages = [("Python", 75.0), ("HTML", 25.0)]
    projects = [
        {
            "name": "diacdev_portfolio",
            "description": "Personal portfolio presenting software, data, AI and SAP projects.",
            "language": "HTML",
            "stargazers_count": 0,
            "updated_at": "2026-12-12",
        },
        {
            "name": "sistema-lanchonete",
            "description": "Python terminal system for products, collaborators and orders, with administrator and collaborator profiles.",
            "language": "Python",
            "stargazers_count": 0,
            "updated_at": "2026-12-07",
        },
        {
            "name": "HR-Enrollment-Analytics",
            "description": "HR enrollment analysis with data modeling and indicators using Python, SQL and SQLite.",
            "language": "Python",
            "stargazers_count": 0,
            "updated_at": "2026-09-30",
        },
        {
            "name": "Financial Manager",
            "description": "Personal finance web app in development with Django, Python and SQLite.",
            "language": "Python",
            "stargazers_count": 0,
            "updated_at": "in development",
        },
    ]
    known = {
        "2026-08-29": 1,
        "2026-09-28": 2,
        "2026-09-30": 1,
        "2026-12-07": 5,
        "2026-12-12": 4,
        "2026-12-19": 5,
    }
    end = date(2026, 12, 19)
    start = end - timedelta(days=364)
    days = []
    current = start
    while current <= end:
        key = current.isoformat()
        days.append({"date": key, "count": known.get(key, 0)})
        current += timedelta(days=1)
    return user, languages, projects, days, sum(known.values())


def write_assets(output: Path, user: dict[str, Any], languages: list[tuple[str, float]], projects: list[dict[str, Any]], days: list[dict[str, Any]], total: int) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        files = {
            f"header-{theme}.svg": header_svg(theme),
            f"about-{theme}.svg": about_svg(theme),
            f"stats-{theme}.svg": stats_svg(theme, user),
            f"languages-{theme}.svg": languages_svg(theme, languages),
            f"projects-{theme}.svg": projects_svg(theme, projects),
            f"footer-{theme}.svg": footer_svg(theme),
        }
        if days:
            files[f"contributions-{theme}.svg"] = contributions_svg(theme, days, total)
        for filename, content in files.items():
            (output / filename).write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="gust-diac")
    parser.add_argument("--output", default="assets")
    parser.add_argument("--offline-sample", action="store_true")
    args = parser.parse_args()

    if args.offline_sample:
        data = sample_data()
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        try:
            data = fetch_github(args.username, token)
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            print(f"Error fetching GitHub data: {exc}", file=sys.stderr)
            return 1

    write_assets(Path(args.output), *data)
    print(f"Generated profile SVGs in {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
