#!/usr/bin/env python3
"""Generate Gustavo's ultra-personalized animated GitHub profile cards.

Every visual section is a local SVG with embedded CSS/SMIL animation. The
README therefore needs no JavaScript and no external badge or image service.
Run with --offline-sample to regenerate the initial cards without network.
Live runs use the GitHub API and, when GITHUB_TOKEN is present, GraphQL for
the contribution calendar.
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
        "bg": "#06100a",
        "panel": "#0a1a10",
        "panel2": "#0f2717",
        "panel3": "#12331e",
        "border": "#1f5132",
        "grid": "#10301b",
        "text": "#eafff1",
        "muted": "#a7cdb2",
        "soft": "#c9ecd3",
        "accent": "#39ff88",
        "accent2": "#00d084",
        "warn": "#d7ff5f",
        "empty": "#14291a",
        "shadow": "#000000",
    },
    "light": {
        "bg": "#f2fff6",
        "panel": "#ffffff",
        "panel2": "#e9f9ee",
        "panel3": "#d8f3e0",
        "border": "#91cf9f",
        "grid": "#c9ead2",
        "text": "#0d2415",
        "muted": "#4f6f5a",
        "soft": "#244c32",
        "accent": "#008f4c",
        "accent2": "#00a86b",
        "warn": "#668c00",
        "empty": "#dcefe2",
        "shadow": "#9fc7aa",
    },
}

LANG_COLORS = {
    "Python": "#3776ab",
    "HTML": "#e34c26",
    "CSS": "#1572b6",
    "JavaScript": "#d6b800",
    "TypeScript": "#3178c6",
    "SQL": "#4479a1",
    "Shell": "#5da83d",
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
    <stop offset="0" stop-color="{theme['accent']}" stop-opacity=".26"/>
    <stop offset=".52" stop-color="{theme['accent']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{theme['warn']}" stop-opacity=".14"/>
  </linearGradient>
  <linearGradient id="accentLine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{theme['accent']}"/>
    <stop offset="1" stop-color="{theme['warn']}"/>
  </linearGradient>
  <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="{theme['shadow']}" flood-opacity=".22"/>
  </filter>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .sans {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    .fade {{ opacity: 0; animation: fade .8s ease forwards; }}
    .d1 {{ animation-delay: .10s; }} .d2 {{ animation-delay: .20s; }}
    .d3 {{ animation-delay: .30s; }} .d4 {{ animation-delay: .40s; }}
    .d5 {{ animation-delay: .50s; }} .d6 {{ animation-delay: .60s; }}
    .d7 {{ animation-delay: .70s; }} .d8 {{ animation-delay: .80s; }}
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    .scan {{ animation: scan 6s ease-in-out infinite alternate; }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    .float {{ animation: float 4.5s ease-in-out infinite alternate; }}
    .bar {{ transform-origin: left center; animation: grow 1.15s ease-out both; }}
    .dash {{ stroke-dasharray: 8 10; animation: dash 1.4s linear infinite; }}
    .role {{ opacity: 0; animation: roleCycle 12s ease-in-out infinite; }}
    .role2 {{ animation-delay: 3s; }} .role3 {{ animation-delay: 6s; }} .role4 {{ animation-delay: 9s; }}
    @keyframes fade {{ from {{ opacity: 0; transform: translateY(9px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes blink {{ 0%, 48% {{ opacity: 1; }} 49%, 100% {{ opacity: 0; }} }}
    @keyframes scan {{ from {{ transform: translateX(-190px); opacity: .06; }} to {{ transform: translateX(1210px); opacity: .24; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: .42; }} 50% {{ opacity: 1; }} }}
    @keyframes float {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-9px); }} }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    @keyframes dash {{ to {{ stroke-dashoffset: -18; }} }}
    @keyframes roleCycle {{
      0% {{ opacity: 0; transform: translateY(12px); }}
      4% {{ opacity: 1; transform: translateY(0); }}
      21% {{ opacity: 1; transform: translateY(0); }}
      25%, 100% {{ opacity: 0; transform: translateY(-10px); }}
    }}
  </style>
</defs>
<rect width="{width}" height="{height}" rx="26" fill="{theme['bg']}"/>
<rect width="{width}" height="{height}" rx="26" fill="url(#grid)"/>
<rect width="{width}" height="{height}" rx="26" fill="url(#glow)"/>
<rect class="scan" x="0" y="0" width="110" height="{height}" fill="{theme['accent']}" opacity=".10"/>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="25" fill="none" stroke="{theme['border']}" stroke-width="2"/>
'''


def terminal_dots(x: int, y: int, theme: dict[str, str]) -> str:
    return "".join(
        f'<circle cx="{x + i * 24}" cy="{y}" r="6" fill="{color}"/>'
        for i, color in enumerate(["#ff5f57", "#febc2e", theme["accent"]])
    )


def section_head(command: str, title: str, theme: dict[str, str], x: int = 48, y: int = 56) -> str:
    return f'''
<text class="mono fade" x="{x}" y="{y}" font-size="21" font-weight="700" fill="{theme['accent']}">{esc(command)}</text>
<text class="sans fade d1" x="{x}" y="{y + 38}" font-size="31" font-weight="800" fill="{theme['text']}">{esc(title)}</text>
<rect class="bar" x="{x}" y="{y + 54}" width="118" height="5" rx="3" fill="url(#accentLine)"/>'''


def chip(x: int, y: int, label: str, theme: dict[str, str], size: int = 17) -> tuple[str, int]:
    width = int(30 + len(label) * (size * 0.58))
    svg = f'''
<g>
  <rect x="{x}" y="{y}" width="{width}" height="34" rx="17" fill="{theme['panel2']}" stroke="{theme['border']}"/>
  <circle cx="{x + 16}" cy="{y + 17}" r="4" fill="{theme['accent']}"/>
  <text class="mono" x="{x + 28}" y="{y + 23}" font-size="{size}" fill="{theme['soft']}">{esc(label)}</text>
</g>'''
    return svg, width


def chips_row(labels: list[str], x: int, y: int, max_x: int, theme: dict[str, str], size: int = 17, gap: int = 10, row_gap: int = 44) -> str:
    out: list[str] = []
    cx, cy = x, y
    for label in labels:
        width = int(30 + len(label) * (size * 0.58))
        if cx + width > max_x and cx > x:
            cx = x
            cy += row_gap
        item, width = chip(cx, cy, label, theme, size)
        out.append(item)
        cx += width + gap
    return "".join(out)


def icon_mark(x: int, y: int, glyph: str, theme: dict[str, str], radius: int = 27) -> str:
    return f'''
<g class="float">
  <circle cx="{x}" cy="{y}" r="{radius}" fill="{theme['panel3']}" stroke="{theme['border']}" stroke-width="2"/>
  <circle class="pulse" cx="{x}" cy="{y}" r="{radius + 7}" fill="none" stroke="{theme['accent']}" stroke-opacity=".45"/>
  <text class="mono" x="{x}" y="{y + 8}" text-anchor="middle" font-size="21" font-weight="800" fill="{theme['accent']}">{esc(glyph)}</text>
</g>'''


def header_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    roles = [
        ("Data & Automation", "role"),
        ("Software Development", "role role2"),
        ("SAP IS-U", "role role3"),
        ("AI explorer", "role role4"),
    ]
    role_text = "".join(
        f'<text class="mono {cls}" x="104" y="274" font-size="31" font-weight="700" fill="{t["accent"]}">{esc(role)}</text>'
        for role, cls in roles
    )
    particles = []
    positions = [(790, 82), (850, 58), (1128, 76), (1150, 178), (770, 330), (1118, 348), (1018, 52)]
    for i, (x, y) in enumerate(positions):
        particles.append(
            f'<circle class="pulse" cx="{x}" cy="{y}" r="{3 + i % 3}" fill="{t["accent"]}">'
            f'<animate attributeName="cy" values="{y};{y - 12};{y}" dur="{3 + i % 4}s" repeatCount="indefinite"/></circle>'
        )
    return f'''{svg_open(1200, 450, "Gustavo Diaciunas", t)}
{terminal_dots(48, 48, t)}
<text class="mono fade" x="128" y="55" font-size="19" fill="{t['muted']}">~/gust-diac/profile</text>
<text class="mono fade d1" x="1138" y="55" text-anchor="end" font-size="18" fill="{t['muted']}">status: building</text>
<text class="mono fade d1" x="56" y="118" font-size="24" fill="{t['accent']}">$ whoami</text>
<text class="sans fade d2" x="54" y="196" font-size="72" font-weight="900" fill="{t['text']}">Gustavo Diaciunas</text>
<text class="mono fade d3" x="58" y="238" font-size="23" fill="{t['muted']}">@gust-diac</text>
<text class="mono fade d3" x="58" y="274" font-size="31" font-weight="700" fill="{t['muted']}">&gt;</text>
{role_text}
<rect class="blink" x="438" y="247" width="14" height="32" fill="{t['accent']}"/>
<text class="sans fade d4" x="58" y="326" font-size="22" fill="{t['soft']}">Systems Analysis and Development student at UMC</text>
{chips_row(["Suzano, SP", "English C1", "Open to tech internship"], 56, 352, 760, t, 17)}
<g class="fade d3" filter="url(#softShadow)">
  <rect x="824" y="104" width="316" height="272" rx="28" fill="{t['panel']}" stroke="{t['border']}" stroke-width="2"/>
  <rect x="824" y="104" width="316" height="54" rx="28" fill="{t['panel2']}"/>
  {terminal_dots(856, 131, t)}
  <text class="mono" x="936" y="139" font-size="17" fill="{t['muted']}">identity.json</text>
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0 982 232" to="360 982 232" dur="18s" repeatCount="indefinite"/>
    <circle cx="982" cy="232" r="72" fill="none" stroke="{t['border']}" stroke-width="2" stroke-dasharray="7 12"/>
    <circle cx="982" cy="160" r="7" fill="{t['accent']}"/>
    <circle cx="1054" cy="232" r="5" fill="{t['warn']}"/>
    <circle cx="982" cy="304" r="5" fill="{t['accent2']}"/>
  </g>
  <circle cx="982" cy="232" r="56" fill="{t['panel3']}" stroke="{t['accent']}" stroke-width="2"/>
  <text class="sans" x="982" y="251" text-anchor="middle" font-size="46" font-weight="900" fill="{t['text']}">GD</text>
  <text class="mono" x="982" y="340" text-anchor="middle" font-size="17" fill="{t['muted']}">"versatility": true</text>
</g>
{''.join(particles)}
</svg>
'''


def about_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    cards = [
        ("01", "DATA + AUTOMATION", "Power BI, DAX, Power Query", "and Power Automate"),
        ("02", "SOFTWARE", "Python, Django, SQL,", "SQLite and web basics"),
        ("03", "PROCESS + SAP", "SAP IS-U, customer", "operations and processes"),
    ]
    body = []
    for i, (num, title, line1, line2) in enumerate(cards):
        x = 48 + i * 376
        body.append(f'''
<g class="fade d{i + 3}" filter="url(#softShadow)">
  <rect x="{x}" y="238" width="336" height="142" rx="20" fill="{t['panel']}" stroke="{t['border']}"/>
  {icon_mark(x + 48, 286, num, t, 25)}
  <text class="mono" x="{x + 88}" y="294" font-size="18" font-weight="800" fill="{t['text']}">{title}</text>
  <text class="sans" x="{x + 30}" y="340" font-size="20" fill="{t['muted']}">{line1}</text>
  <text class="sans" x="{x + 30}" y="368" font-size="20" fill="{t['muted']}">{line2}</text>
</g>''')
    return f'''{svg_open(1200, 430, "About and focus", t)}
{section_head("$ cat about.md", "About / focus", t)}
<text class="sans fade d2" x="48" y="164" font-size="24" fill="{t['soft']}">I already work with technology in corporate environments: IT support,</text>
<text class="sans fade d2" x="48" y="198" font-size="24" fill="{t['soft']}">HR data and automation at EuroChem, and SAP IS-U operations for EDP.</text>
<text class="mono fade d3" x="48" y="230" font-size="19" fill="{t['muted']}">My versatility is intentional. One approach connects every track:</text>
{''.join(body)}
</svg>
'''


def skills_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    groups = [
        ("</>", "Development", ["Python", "Django", "SQL", "SQLite", "HTML", "CSS", "JavaScript", "Git", "GitHub"]),
        ("BI", "Data / BI", ["Power BI", "DAX", "Power Query", "Excel", "Pandas", "KPIs", "Dashboards"]),
        ("AUTO", "Automation", ["Power Automate", "Workflow automation", "Process improvement"]),
        ("SAP", "Enterprise / SAP", ["SAP IS-U", "Customer operations", "Process analysis"]),
        ("AI", "AI exploration", ["Prompt engineering", "AI workflows", "Practical experiments"]),
        ("C1", "Languages", ["Portuguese", "English C1", "EF SET certified"]),
    ]
    panels = []
    for i, (glyph, title, labels) in enumerate(groups):
        x = 48 + (i % 2) * 568
        y = 150 + (i // 2) * 176
        panels.append(f'''
<g class="fade d{(i % 4) + 2}" filter="url(#softShadow)">
  <rect x="{x}" y="{y}" width="536" height="158" rx="20" fill="{t['panel']}" stroke="{t['border']}"/>
  {icon_mark(x + 48, y + 48, glyph, t, 27)}
  <text class="sans" x="{x + 90}" y="{y + 57}" font-size="24" font-weight="800" fill="{t['text']}">{esc(title)}</text>
  {chips_row(labels, x + 28, y + 78, x + 512, t, 15, 8, 38)}
</g>''')
    return f'''{svg_open(1200, 710, "Skills arsenal", t)}
{section_head("$ ls ./skills", "Skills arsenal", t)}
<text class="sans fade d2" x="48" y="136" font-size="20" fill="{t['muted']}">Supported skills only. AI is an exploration track, not a finished specialty.</text>
{''.join(panels)}
</svg>
'''


def achievements_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    cards = [
        ("400+", "enrollments per semester", "Automated with Power Automate", "at EuroChem HR"),
        ("VP", "People & Culture", "Power BI hub presented with", "my manager to the VP"),
        ("C1", "English certified", "EF SET certification while", "balancing work and study"),
        ("v1", "Financial Manager", "First working Django app with", "real personal finance data"),
    ]
    body = []
    for i, (big, title, line1, line2) in enumerate(cards):
        x = 48 + (i % 2) * 568
        y = 150 + (i // 2) * 168
        body.append(f'''
<g class="fade d{i + 2}" filter="url(#softShadow)">
  <rect x="{x}" y="{y}" width="536" height="144" rx="22" fill="{t['panel']}" stroke="{t['border']}"/>
  <rect x="{x}" y="{y}" width="10" height="144" rx="5" fill="url(#accentLine)"/>
  <text class="sans" x="{x + 38}" y="{y + 82}" font-size="52" font-weight="900" fill="{t['accent']}">{esc(big)}</text>
  <text class="sans" x="{x + 190}" y="{y + 52}" font-size="24" font-weight="800" fill="{t['text']}">{esc(title)}</text>
  <text class="sans" x="{x + 190}" y="{y + 88}" font-size="20" fill="{t['muted']}">{esc(line1)}</text>
  <text class="sans" x="{x + 190}" y="{y + 116}" font-size="20" fill="{t['muted']}">{esc(line2)}</text>
</g>''')
    return f'''{svg_open(1200, 510, "Achievements", t)}
{section_head("$ git log --achievements", "Proof, not adjectives", t)}
{''.join(body)}
</svg>
'''


def experience_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    entries = [
        ("Nov 2026 - present", "Customer Service Representative, EDP via NeoHype", "SAP IS-U, customer operations, large systems and responsibility with client data."),
        ("Jul 2025 - Nov 2025", "HR Apprentice, EuroChem Brasil", "Power Automate, Power BI, DAX, Power Query, HR indicators and executive presentation."),
        ("Aug 2024 - Jul 2025", "IT Support Apprentice, EuroChem Brasil", "User support, troubleshooting, infrastructure basics and real operational problems."),
    ]
    rows = []
    for i, (period, role, desc) in enumerate(entries):
        y = 184 + i * 118
        rows.append(f'''
<g class="fade d{i + 2}">
  <circle class="pulse" cx="92" cy="{y}" r="13" fill="{t['panel3']}" stroke="{t['accent']}" stroke-width="3"/>
  <text class="mono" x="132" y="{y - 28}" font-size="18" font-weight="700" fill="{t['accent']}">{esc(period)}</text>
  <text class="sans" x="132" y="{y + 4}" font-size="25" font-weight="800" fill="{t['text']}">{esc(role)}</text>
  <text class="sans" x="132" y="{y + 38}" font-size="20" fill="{t['muted']}">{esc(desc)}</text>
</g>''')
    return f'''{svg_open(1200, 510, "Experience timeline", t)}
{section_head("$ git log --experience", "Experience timeline", t)}
<line class="dash" x1="92" y1="176" x2="92" y2="452" stroke="{t['accent']}" stroke-width="3" stroke-linecap="round"/>
{''.join(rows)}
</svg>
'''


PROJECT_DEFS = [
    {
        "key": "portfolio",
        "repo": "diacdev_portfolio",
        "glyph": "WEB",
        "title": "Personal Portfolio",
        "description": "Public portfolio presenting my work across software, data, AI and SAP.",
        "stack": ["HTML", "CSS", "JavaScript"],
        "status": "live",
    },
    {
        "key": "lanchonete",
        "repo": "sistema-lanchonete",
        "glyph": "CRUD",
        "title": "Sistema de Lanchonete",
        "description": "Terminal system for products, collaborators and orders, with separate admin and collaborator profiles.",
        "stack": ["Python", "CRUD", "Text files"],
        "status": "public repo",
    },
    {
        "key": "hr",
        "repo": "HR-Enrollment-Analytics",
        "glyph": "HR",
        "title": "HR Enrollment Analytics",
        "description": "HR enrollment analysis, data modeling and indicators connected to real HR process experience.",
        "stack": ["Python", "SQL", "SQLite"],
        "status": "public repo",
    },
    {
        "key": "financial",
        "repo": "",
        "glyph": "R$",
        "title": "Financial Manager",
        "description": "Personal finance app with transaction list and income/expense form. Built with real data, still evolving.",
        "stack": ["Django", "Python", "SQLite"],
        "status": "in development",
    },
]


def project_svg(theme_name: str, definition: dict[str, Any], dynamic: dict[str, Any] | None) -> str:
    t = THEMES[theme_name]
    dynamic = dynamic or {}
    stars = dynamic.get("stargazers_count")
    updated = str(dynamic.get("updated_at", ""))[:10]
    meta = definition["status"]
    if stars is not None:
        meta += f"  ·  ★ {stars}"
    if updated:
        meta += f"  ·  {updated}"
    desc_lines = wrap_text(definition["description"], 43, 3)
    desc = "".join(
        f'<text class="sans fade d{i + 3}" x="42" y="{158 + i * 29}" font-size="20" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    return f'''{svg_open(590, 340, definition["title"], t)}
{terminal_dots(42, 44, t)}
<text class="mono fade" x="122" y="51" font-size="16" fill="{t['muted']}">./projects/{esc(definition['key'])}</text>
{icon_mark(72, 104, definition['glyph'], t, 30)}
<text class="sans fade d2" x="122" y="112" font-size="29" font-weight="900" fill="{t['text']}">{esc(definition['title'])}</text>
{desc}
{chips_row(definition['stack'], 42, 252, 548, t, 15, 8, 40)}
<line x1="42" y1="304" x2="548" y2="304" stroke="{t['border']}"/>
<text class="mono fade d5" x="42" y="329" font-size="16" fill="{t['accent']}">{esc(meta)}</text>
<text class="mono fade d5" x="548" y="329" text-anchor="end" font-size="16" fill="{t['muted']}">open -&gt;</text>
</svg>
'''


def quest_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    quests = [
        ("NOW", "First tech internship", "Development, data/BI, automation/AI or SAP in São Paulo."),
        ("BUILD", "Financial Manager evolution", "Monthly totals, edit/delete, Excel validation, reports."),
        ("RESEARCH", "Scientific initiation in AI", "Research with method, not only content consumption."),
        ("PEOPLE", "Hackathons and events", "Build with people, learn outside my usual environment."),
        ("FOUNDATION", "SQL, Pandas and CS", "Theory and patterns first, then real project application."),
    ]
    rows = []
    for i, (tag, title, desc) in enumerate(quests):
        y = 158 + i * 82
        rows.append(f'''
<g class="fade d{(i % 4) + 2}">
  <rect x="48" y="{y}" width="1104" height="64" rx="18" fill="{t['panel']}" stroke="{t['border']}"/>
  <rect x="70" y="{y + 16}" width="132" height="32" rx="16" fill="{t['panel3']}" stroke="{t['border']}"/>
  <text class="mono" x="136" y="{y + 38}" text-anchor="middle" font-size="15" font-weight="800" fill="{t['accent']}">{esc(tag)}</text>
  <text class="sans" x="232" y="{y + 40}" font-size="23" font-weight="800" fill="{t['text']}">{esc(title)}</text>
  <text class="sans" x="600" y="{y + 40}" font-size="18" fill="{t['muted']}">{esc(desc)}</text>
</g>''')
    return f'''{svg_open(1200, 575, "Current quest and roadmap", t)}
{section_head("$ cat roadmap.md", "Current quest", t)}
{''.join(rows)}
</svg>
'''


def mindset_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    fence_posts = "".join(
        f'<g><rect x="{830 + i * 58}" y="178" width="18" height="150" rx="5" fill="{t["panel3"]}" stroke="{t["border"]}"/>'
        f'<path d="M{830 + i * 58} 178 L{839 + i * 58} 158 L{848 + i * 58} 178" fill="{t["accent"]}" opacity=".75"/></g>'
        for i in range(5)
    )
    return f'''{svg_open(1200, 410, "How I think", t)}
{section_head("$ cat mindset.txt", "How I think", t)}
<text class="sans fade d2" x="48" y="176" font-size="31" font-weight="900" fill="{t['text']}">Understand the structure.</text>
<text class="sans fade d3" x="48" y="218" font-size="31" font-weight="900" fill="{t['text']}">Improve the process.</text>
<text class="sans fade d4" x="48" y="260" font-size="31" font-weight="900" fill="{t['accent']}">Turn analysis into action.</text>
<text class="sans fade d5" x="48" y="322" font-size="21" fill="{t['muted']}">Before tearing down a fence, I try to understand why it was built.</text>
<text class="sans fade d5" x="48" y="352" font-size="21" fill="{t['muted']}">Then I use technology to solve the problem once.</text>
<g class="fade d4">
  <line x1="806" y1="228" x2="1118" y2="228" stroke="{t['accent']}" stroke-width="8" stroke-linecap="round"/>
  <line x1="806" y1="292" x2="1118" y2="292" stroke="{t['accent2']}" stroke-width="8" stroke-linecap="round"/>
  {fence_posts}
  <text class="mono" x="962" y="368" text-anchor="middle" font-size="17" fill="{t['muted']}">Chesterton's fence</text>
</g>
</svg>
'''


def funfact_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''{svg_open(1200, 270, "Fun fact", t)}
{section_head("$ echo $FUN_FACT", "Fun fact", t)}
{icon_mark(92, 196, ":)", t, 34)}
<text class="sans fade d2" x="152" y="188" font-size="27" font-weight="700" fill="{t['text']}">While everyone applies online, I still print my résumé,</text>
<text class="sans fade d3" x="152" y="228" font-size="27" font-weight="700" fill="{t['text']}">dress well, and introduce myself to managers in person.</text>
</svg>
'''


def stats_svg(theme_name: str, data: dict[str, Any], total_contributions: int) -> str:
    t = THEMES[theme_name]
    stats = [
        ("Repositories", data.get("public_repos", 0)),
        ("Followers", data.get("followers", 0)),
        ("Following", data.get("following", 0)),
        ("Stars earned", data.get("stars", 0)),
        ("Contributions / year", total_contributions),
    ]
    rows = []
    for i, (label, value) in enumerate(stats):
        y = 104 + i * 42
        rows.append(f'''
<g class="fade d{(i % 4) + 1}">
  <circle class="pulse" cx="54" cy="{y - 7}" r="5" fill="{t['accent']}"/>
  <text class="sans" x="76" y="{y}" font-size="21" fill="{t['muted']}">{label}</text>
  <text class="mono" x="520" y="{y}" text-anchor="end" font-size="25" font-weight="800" fill="{t['text']}">{value}</text>
</g>''')
    return f'''{svg_open(590, 310, "GitHub stats", t)}
<text class="mono fade" x="42" y="52" font-size="22" font-weight="800" fill="{t['accent']}">$ github --stats</text>
<text class="sans fade d1" x="42" y="80" font-size="17" fill="{t['muted']}">Updated automatically by GitHub Actions</text>
{''.join(rows)}
</svg>
'''


def languages_svg(theme_name: str, languages: list[tuple[str, float]]) -> str:
    t = THEMES[theme_name]
    rows = []
    for i, (name, pct) in enumerate(languages[:5]):
        y = 104 + i * 42
        width = max(8, int(300 * pct / 100))
        color = LANG_COLORS.get(name, t["accent2"])
        rows.append(f'''
<g class="fade d{(i % 4) + 1}">
  <circle cx="52" cy="{y - 7}" r="7" fill="{color}"/>
  <text class="sans" x="72" y="{y}" font-size="19" fill="{t['text']}">{esc(name)}</text>
  <rect x="205" y="{y - 16}" width="300" height="12" rx="6" fill="{t['empty']}"/>
  <rect class="bar" x="205" y="{y - 16}" width="{width}" height="12" rx="6" fill="{color}"/>
  <text class="mono" x="552" y="{y}" text-anchor="end" font-size="17" fill="{t['muted']}">{pct:.1f}%</text>
</g>''')
    if not rows:
        rows.append(f'<text class="sans" x="42" y="140" font-size="20" fill="{t["muted"]}">Language data will appear after the first update.</text>')
    return f'''{svg_open(590, 310, "Most used languages", t)}
<text class="mono fade" x="42" y="52" font-size="22" font-weight="800" fill="{t['accent']}">$ github --languages</text>
<text class="sans fade d1" x="42" y="80" font-size="17" fill="{t['muted']}">By bytes across public repositories</text>
{''.join(rows)}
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
    if not days:
        end = date.today()
        start = end - timedelta(days=364)
        days = [
            {"date": (start + timedelta(days=i)).isoformat(), "count": 0}
            for i in range(365)
        ]
        total = 0
    first = date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7
    cells = []
    for i, day in enumerate(days[-371:]):
        pos = i + offset
        col, row = divmod(pos, 7)
        x = 54 + col * 20
        y = 112 + row * 20
        count = int(day.get("count", 0))
        cells.append(
            f'<rect x="{x}" y="{y}" width="15" height="15" rx="4" fill="{colors[contribution_level(count)]}">'
            f'<title>{esc(day.get("date", ""))}: {count} contributions</title></rect>'
        )
    legend = "".join(
        f'<rect x="{930 + i * 24}" y="282" width="16" height="16" rx="4" fill="{color}"/>'
        for i, color in enumerate(colors)
    )
    return f'''{svg_open(1200, 340, "Contribution graph", t)}
<text class="mono fade" x="48" y="56" font-size="23" font-weight="800" fill="{t['accent']}">$ git log --activity</text>
<text class="sans fade d1" x="48" y="90" font-size="20" fill="{t['muted']}">{total} contributions in the last year</text>
{''.join(cells)}
<text class="sans" x="875" y="296" font-size="16" fill="{t['muted']}">Less</text>
{legend}
<text class="sans" x="1062" y="296" font-size="16" fill="{t['muted']}">More</text>
</svg>
'''


def contact_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    cards = [
        ("WEB", "Portfolio", "diacdev.netlify.app"),
        ("in", "LinkedIn", "gustavo-diaciunas"),
        ("GH", "GitHub", "@gust-diac"),
    ]
    body = []
    for i, (glyph, title, detail) in enumerate(cards):
        x = 48 + i * 376
        body.append(f'''
<g class="fade d{i + 2}" filter="url(#softShadow)">
  <rect x="{x}" y="150" width="336" height="126" rx="22" fill="{t['panel']}" stroke="{t['border']}"/>
  {icon_mark(x + 54, 213, glyph, t, 30)}
  <text class="sans" x="{x + 104}" y="205" font-size="25" font-weight="900" fill="{t['text']}">{title}</text>
  <text class="mono" x="{x + 104}" y="238" font-size="17" fill="{t['muted']}">{detail}</text>
</g>''')
    return f'''{svg_open(1200, 305, "Connect with Gustavo", t)}
{section_head("$ ./connect.sh", "Connect with me", t)}
{''.join(body)}
</svg>
'''


def footer_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''{svg_open(1200, 170, "Git footer", t)}
{terminal_dots(48, 48, t)}
<text class="mono fade" x="128" y="55" font-size="18" fill="{t['muted']}">~/gust-diac</text>
<text class="mono fade d1" x="56" y="118" font-size="24" fill="{t['accent']}">$ git push origin main</text>
<text class="mono fade d2" x="470" y="118" font-size="22" fill="{t['muted']}">Everything up-to-date</text>
<rect class="blink" x="762" y="96" width="12" height="25" fill="{t['accent']}"/>
<text class="mono fade d3" x="1138" y="118" text-anchor="end" font-size="18" fill="{t['muted']}">local SVG, updated by Actions</text>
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
    by_name = {str(project.get("name", "")): project for project in projects}
    for theme in THEMES:
        files = {
            f"header-{theme}.svg": header_svg(theme),
            f"about-{theme}.svg": about_svg(theme),
            f"skills-{theme}.svg": skills_svg(theme),
            f"achievements-{theme}.svg": achievements_svg(theme),
            f"experience-{theme}.svg": experience_svg(theme),
            f"quest-{theme}.svg": quest_svg(theme),
            f"mindset-{theme}.svg": mindset_svg(theme),
            f"funfact-{theme}.svg": funfact_svg(theme),
            f"stats-{theme}.svg": stats_svg(theme, user, total),
            f"languages-{theme}.svg": languages_svg(theme, languages),
            f"contributions-{theme}.svg": contributions_svg(theme, days, total),
            f"contact-{theme}.svg": contact_svg(theme),
            f"footer-{theme}.svg": footer_svg(theme),
        }
        for definition in PROJECT_DEFS:
            dynamic = by_name.get(definition["repo"]) if definition["repo"] else None
            files[f"project-{definition['key']}-{theme}.svg"] = project_svg(theme, definition, dynamic)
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
        token = os.environ.get("GITHUB_TOKEN") or None
        try:
            data = fetch_github(args.username, token)
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            print(f"Error fetching GitHub data: {exc}", file=sys.stderr)
            return 1

    write_assets(Path(args.output), *data)
    print(f"Generated ultra profile SVGs in {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
