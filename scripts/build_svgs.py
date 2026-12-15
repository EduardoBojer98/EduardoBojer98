"""Generate the profile SVGs (light + dark). Run: python scripts/build_svgs.py"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(line="#30363d", text="#e6edf3", dim="#8b949e", accent="#3fb950"),
    "light": dict(line="#d0d7de", text="#1f2328", dim="#59636e", accent="#1a7f37"),
}
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace'
ROLES = ["WordPress", "Shopify", "React", "TypeScript"]
ROLE_STEP = 2.5  # seconds each role stays on screen

PROJECTS = [
    ("sitecourier", "PHP", "Self-hosted WordPress migrations and backups. Push, pull, clone, roll back."),
    ("claude-code-toolkit", "TypeScript", "Ready-to-install Claude Code setup for web devs: agents, skills, safety hooks."),
    ("hyprism", "QML", "Hyprland + Quickshell desktop for Arch, CachyOS and Fedora. One-command install."),
]


def css(t):
    # Every animation is transform/opacity/stroke only, plays on load, and is off under reduced motion.
    n = len(ROLES) * ROLE_STEP
    return f"""<style>
    text {{ font-family: {MONO}; font-weight: 400; }}
    .text {{ fill: {t['text']}; }} .dim {{ fill: {t['dim']}; }} .acc {{ fill: {t['accent']}; }} .ghost {{ fill-opacity: 0; }}
    .k {{ animation: k .01s linear var(--s) both; }}
    @keyframes k {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    .in {{ animation: in .6s ease-out var(--s) both; }}
    @keyframes in {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    .cursor {{ animation: blink 1.1s step-end infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    .role {{ opacity: 0; animation: role {n}s ease-in-out var(--s) infinite; }}
    @keyframes role {{
      0% {{ opacity: 0; transform: translateY(10px); }}
      {40 / len(ROLES):.1f}%, {100 / len(ROLES) - 4:.1f}% {{ opacity: 1; transform: none; }}
      {100 / len(ROLES):.1f}%, 100% {{ opacity: 0; transform: translateY(-10px); }}
    }}
    .draw {{ stroke-dasharray: 1200; animation: draw 1.4s cubic-bezier(.2,.7,.2,1) var(--s) both; }}
    @keyframes draw {{ from {{ stroke-dashoffset: 1200; stroke: {t['accent']}; }} 60% {{ stroke: {t['accent']}; }} to {{ stroke-dashoffset: 0; stroke: {t['line']}; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .k, .in, .cursor, .draw, .role {{ animation: none; }}
      .r0 {{ opacity: 1; }}
    }}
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
    lead = "Full-stack web developer building with "
    # Each role repeats the lead as invisible text, so it lines up whatever monospace font the viewer has.
    roles = "\n".join(
        f'  <text class="role r{i}" x="0" y="156" font-size="22" style="--s:{done + 0.6 + i * ROLE_STEP:.2f}s">'
        f'<tspan class="ghost">{lead}</tspan><tspan class="acc">{r}</tspan></text>' for i, r in enumerate(ROLES))
    return svg(t, 190, "Eduardo Bojer, full-stack web developer building with " + ", ".join(ROLES), f"""  <text class="dim" x="0" y="36" font-size="20">{prompt}</text>
  <text class="text in" x="0" y="104" font-size="52" letter-spacing="-1" style="--s:{done + 0.1:.2f}s">Eduardo Bojer<tspan class="acc cursor">_</tspan></text>
  <text class="dim in" x="0" y="156" font-size="22" style="--s:{done + 0.4:.2f}s">{lead}</text>
{roles}""")


def label(t):
    prompt, _ = typed("ls projects/", 0.1, 0.05)
    return svg(t, 50, "Projects", f'  <text class="dim" x="0" y="34" font-size="20">{prompt}</text>')


def row(t, i, name, lang, desc):
    # One project per full-width row, so text stays readable at GitHub's ~830px README width.
    s = 0.7 + i * 0.25
    return svg(t, 110, f"{name}: {desc}", f"""  <line class="draw" x1="0" y1="1" x2="1200" y2="1" stroke="{t['line']}" stroke-width="2" style="--s:{s:.2f}s"/>
  <text class="text in" x="0" y="48" font-size="26" style="--s:{s + 0.2:.2f}s">{escape(name)}</text>
  <text class="acc in" x="1200" y="48" font-size="20" text-anchor="end" style="--s:{s + 0.3:.2f}s">{escape(lang)}</text>
  <text class="dim in" x="0" y="88" font-size="22" style="--s:{s + 0.35:.2f}s">{escape(desc)}</text>""")


if __name__ == "__main__":
    assert all(len(d) <= 82 for _, _, d in PROJECTS), "description too long for one row"
    assert len("Full-stack web developer building with ") + max(map(len, ROLES)) <= 82, "role line too long"
    for mode, t in THEMES.items():
        (OUT / f"header-{mode}.svg").write_text(header(t))
        (OUT / f"projects-{mode}.svg").write_text(label(t))
        for i, (name, lang, desc) in enumerate(PROJECTS):
            (OUT / f"project-{name}-{mode}.svg").write_text(row(t, i, name, lang, desc))
    print("ok")
