"""Generate the profile SVGs (light + dark). Run: python scripts/build_svgs.py"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(line="#30363d", text="#e6edf3", dim="#8b949e", accent="#3fb950"),
    "light": dict(line="#d0d7de", text="#1f2328", dim="#59636e", accent="#1a7f37"),
}
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace'


def header(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="190" viewBox="0 0 1200 190" role="img" aria-labelledby="t">
  <title id="t">Eduardo Bojer, full-stack web developer building WordPress, Shopify and React sites</title>
  <style>
    text {{ font-family: {MONO}; font-weight: 400; }}
    .text {{ fill: {t['text']}; }} .dim {{ fill: {t['dim']}; }} .acc {{ fill: {t['accent']}; }}
    .in {{ animation: in .6s ease-out var(--s) both; }}
    @keyframes in {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    .cursor {{ animation: blink 1.1s step-end 1.2s infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .in, .cursor {{ animation: none; }} }}
  </style>
  <text class="dim in" x="0" y="36" font-size="20" style="--s:0s"><tspan class="acc">~ $</tspan> whoami</text>
  <text class="text in" x="0" y="104" font-size="52" letter-spacing="-1" style="--s:.2s">Eduardo Bojer<tspan class="acc cursor">_</tspan></text>
  <text class="dim in" x="0" y="156" font-size="22" style="--s:.45s">Full-stack web developer building WordPress, Shopify and React sites.</text>
</svg>
"""


PROJECTS = [
    ("sitecourier", "PHP", "Self-hosted WordPress migrations and backups. Push, pull, clone, roll back."),
    ("claude-code-toolkit", "TypeScript", "Ready-to-install Claude Code setup for web devs: agents, skills, safety hooks."),
    ("hyprism", "QML", "Hyprland + Quickshell desktop for Arch, CachyOS and Fedora. One-command install."),
]


def svg(t, h, title, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}" role="img" aria-label="{escape(title)}">
  <style>text {{ font-family: {MONO}; font-weight: 400; }} .text {{ fill: {t['text']}; }} .dim {{ fill: {t['dim']}; }} .acc {{ fill: {t['accent']}; }}</style>
{body}
</svg>
"""


def label(t):
    return svg(t, 50, "Projects", '  <text class="dim" x="0" y="34" font-size="20"><tspan class="acc">~ $</tspan> ls projects/</text>')


def row(t, name, lang, desc):
    # One project per full-width row, so text stays readable at GitHub's ~830px README width.
    return svg(t, 110, f"{name}: {desc}", f"""  <line x1="0" y1="1" x2="1200" y2="1" stroke="{t['line']}" stroke-width="2"/>
  <text class="text" x="0" y="48" font-size="26">{escape(name)}</text>
  <text class="acc" x="1200" y="48" font-size="20" text-anchor="end">{escape(lang)}</text>
  <text class="dim" x="0" y="88" font-size="22">{escape(desc)}</text>""")


if __name__ == "__main__":
    assert all(len(d) <= 82 for _, _, d in PROJECTS), "description too long for one row"
    for mode, t in THEMES.items():
        (OUT / f"header-{mode}.svg").write_text(header(t))
        (OUT / f"projects-{mode}.svg").write_text(label(t))
        for name, lang, desc in PROJECTS:
            (OUT / f"project-{name}-{mode}.svg").write_text(row(t, name, lang, desc))
    print("ok")
