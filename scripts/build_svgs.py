"""Generate the profile SVGs (light + dark). Run: python scripts/build_svgs.py

Project rows show each repo's latest version and last update, read from the GitHub API
(set GITHUB_TOKEN to avoid the 60 requests/hour anonymous limit). A daily Action reruns this.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OWNER = "EduardoBojer98"

THEMES = {
    "dark": dict(line="#30363d", text="#e6edf3", dim="#9da7b3", accent="#3fb950",
                 web=["#58a6ff", "#3fb950", "#39c5cf", "#bc8cff", "#ffa657"],
                 ai=["#ff7b72", "#f778ba", "#d29922", "#a5d6ff"]),
    "light": dict(line="#d0d7de", text="#1f2328", dim="#4f5862", accent="#1a7f37",
                  web=["#0969da", "#1a7f37", "#1b7c83", "#8250df", "#bc4c00"],
                  ai=["#cf222e", "#bf3989", "#9a6700", "#0550ae"]),
}
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace'
TECH = {
    "web": ["WordPress", "Shopify", "React", "TypeScript", "PHP"],
    "ai": ["Claude Code", "AI agents", "MCP", "Ollama"],
}

PROJECTS = [
    ("sitecourier", "PHP", "Self-hosted WordPress migrations and backups. Push, pull, clone, roll back."),
    ("claude-code-toolkit", "TypeScript", "Ready-to-install Claude Code setup for web devs: agents, skills, safety hooks."),
    ("hyprism", "QML", "Hyprland + Quickshell desktop for Arch, CachyOS and Fedora. One-command install."),
]


def api(path):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    try:
        with urlopen(Request(f"https://api.github.com/{path}", headers=headers), timeout=20) as r:
            return json.load(r)
    except HTTPError as e:
        if e.code == 404:
            return None
        raise


def ago(iso, now):
    days = (now - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if days < 1:
        return "today"
    if days < 2:
        return "yesterday"
    if days < 30:
        return f"{days} days ago"
    if days < 365:
        return f"{days // 30} month{'s' if days >= 60 else ''} ago"
    return f"{days // 365} year{'s' if days >= 730 else ''} ago"


def meta(repo, now):
    info = api(f"repos/{OWNER}/{repo}")
    release = api(f"repos/{OWNER}/{repo}/releases/latest")
    # shortcut: tags API order is not semver-sorted; fine while tags are created in order.
    version = release["tag_name"] if release else ((api(f"repos/{OWNER}/{repo}/tags") or [{}])[0].get("name"))
    updated = f"updated {ago(info['pushed_at'], now)}"
    return f"{version}, {updated}" if version else updated.capitalize()


def css(t):
    # Every animation is transform/opacity/stroke only, plays on load, and is off under reduced motion.
    return f"""<style>
    text {{ font-family: {MONO}; font-weight: 400; }}
    .text {{ fill: {t['text']}; }} .dim {{ fill: {t['dim']}; }} .acc {{ fill: {t['accent']}; }}
    .k {{ animation: k .01s linear var(--s) both; }}
    @keyframes k {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    .in {{ animation: in .6s ease-out var(--s) both; }}
    @keyframes in {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    .cursor {{ animation: blink 1.1s step-end infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    .draw {{ stroke-dasharray: 1200; animation: draw 1.4s cubic-bezier(.2,.7,.2,1) var(--s) both; }}
    @keyframes draw {{ from {{ stroke-dashoffset: 1200; stroke: {t['accent']}; }} 60% {{ stroke: {t['accent']}; }} to {{ stroke-dashoffset: 0; stroke: {t['line']}; }} }}
    @media (prefers-reduced-motion: reduce) {{ .k, .in, .cursor, .draw {{ animation: none; }} }}
  </style>"""


def typed(cmd, start, gap=0.07):
    """Prompt + command typed one character at a time."""
    chars = "".join(f'<tspan class="k" style="--s:{start + i * gap:.2f}s">{escape(c)}</tspan>' for i, c in enumerate(cmd))
    return f'<tspan class="acc">~ $</tspan> {chars}', start + len(cmd) * gap


def svg(t, h, title, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}" role="img" aria-label="{escape(title)}">
  {css(t)}
{body}
</svg>
"""


def header(t):
    prompt, done = typed("whoami", 0.2)
    # One row per group: a dim label, then each name in its own colour, fading in one after another.
    rows, delay = [], done + 0.7
    for r, (group, names) in enumerate(TECH.items()):
        spans = "".join(
            f'<tspan class="in" dx="{0 if i == 0 else 30}" fill="{t[group][i]}" style="--s:{delay + i * 0.12:.2f}s">{escape(n)}</tspan>'
            for i, n in enumerate(names))
        y = 206 + r * 40
        rows.append(f'  <text class="dim" x="0" y="{y}" font-size="20">{group}</text>\n  <text x="70" y="{y}" font-size="24">{spans}</text>')
        delay += len(names) * 0.12
    title = "Eduardo Bojer, full-stack web developer. " + ". ".join(f"{g}: {', '.join(n)}" for g, n in TECH.items())
    return svg(t, 270, title, f"""  <text class="dim" x="0" y="36" font-size="20">{prompt}</text>
  <text class="text in" x="0" y="104" font-size="52" letter-spacing="-1" style="--s:{done + 0.1:.2f}s">Eduardo Bojer<tspan class="acc cursor">_</tspan></text>
  <text class="text in" x="0" y="158" font-size="26" style="--s:{done + 0.4:.2f}s">Full-stack web developer</text>
{chr(10).join(rows)}""")


def label(t):
    prompt, _ = typed("ls projects/", 0.1, 0.05)
    return svg(t, 50, "Projects", f'  <text class="dim" x="0" y="34" font-size="20">{prompt}</text>')


def row(t, i, name, lang, desc, info):
    # One project per full-width row, so text stays readable at GitHub's ~830px README width.
    s = 0.7 + i * 0.25
    return svg(t, 146, f"{name}: {desc} {info}", f"""  <line class="draw" x1="0" y1="1" x2="1200" y2="1" stroke="{t['line']}" stroke-width="2" style="--s:{s:.2f}s"/>
  <text class="text in" x="0" y="48" font-size="26" style="--s:{s + 0.2:.2f}s">{escape(name)}</text>
  <text class="acc in" x="1200" y="48" font-size="20" text-anchor="end" style="--s:{s + 0.3:.2f}s">{escape(lang)}</text>
  <text class="dim in" x="0" y="88" font-size="22" style="--s:{s + 0.35:.2f}s">{escape(desc)}</text>
  <text class="dim in" x="0" y="124" font-size="18" style="--s:{s + 0.45:.2f}s"><tspan class="acc">#</tspan> {escape(info)}</text>""")


if __name__ == "__main__":
    assert all(len(d) <= 82 for _, _, d in PROJECTS), "description too long for one row"
    assert ago("2026-01-01T00:00:00Z", datetime(2026, 1, 1, 12, tzinfo=timezone.utc)) == "today"
    assert ago("2026-01-01T00:00:00Z", datetime(2026, 3, 15, tzinfo=timezone.utc)) == "2 months ago"
    now = datetime.now(timezone.utc)
    infos = {name: meta(name, now) for name, _, _ in PROJECTS}
    for mode, t in THEMES.items():
        (OUT / f"header-{mode}.svg").write_text(header(t))
        (OUT / f"projects-{mode}.svg").write_text(label(t))
        for i, (name, lang, desc) in enumerate(PROJECTS):
            (OUT / f"project-{name}-{mode}.svg").write_text(row(t, i, name, lang, desc, infos[name]))
    print("ok", infos)
