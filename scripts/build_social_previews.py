"""Render 1280x640 GitHub social preview PNGs in the profile's style.
Run: python scripts/build_social_previews.py   (needs rsvg-convert and JetBrains Mono)
Upload each PNG in the repo's Settings > General > Social preview.
"""
import subprocess
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "social-previews"
BG, LINE, TEXT, DIM, ACC = "#0d1117", "#30363d", "#e6edf3", "#9da7b3", "#3fb950"
FONT = "JetBrainsMono Nerd Font Mono, Noto Sans Mono, monospace"
WRAP = 58  # chars per description line at 32px

REPOS = [
    ("sitecourier", "PHP", "Secure, self-hosted WordPress migrations, backups and environment management. Push, pull, clone, rollback. No cloud, no telemetry."),
    ("claude-code-toolkit", "TypeScript", "Ready-to-install Claude Code setup for web devs: agents, skills, safety hooks, security scan, and free-model fallback via OmniRoute."),
    ("hyprism", "QML", "A Hyprland + Quickshell desktop for Arch/CachyOS and Fedora: 3 themes, a Settings app, one-command install."),
    ("monitor-toggle-tray", "Rust", "Linux tray app that hands external monitors between your laptop and another device: DDC/CI input switch and layout restore in one click."),
]


def card(name, lang, desc):
    lines = wrap(desc, WRAP)
    assert len(lines) <= 3, f"{name}: description needs {len(lines)} lines"
    body = "\n".join(f'  <text x="80" y="{340 + i * 50}" font-size="32" fill="{DIM}">{escape(l)}</text>' for i, l in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640">
  <style>text {{ font-family: {FONT}; font-weight: 400; }}</style>
  <rect width="1280" height="640" fill="{BG}"/>
  <rect width="1280" height="8" fill="{ACC}"/>
  <text x="80" y="120" font-size="30" fill="{DIM}"><tspan fill="{ACC}">~ $</tspan> cd {escape(name)}</text>
  <text x="76" y="250" font-size="88" letter-spacing="-2" fill="{TEXT}">{escape(name)}<tspan fill="{ACC}">_</tspan></text>
{body}
  <line x1="80" y1="510" x2="1200" y2="510" stroke="{LINE}" stroke-width="2"/>
  <text x="80" y="566" font-size="28" fill="{ACC}">{escape(lang)}</text>
  <text x="1200" y="566" font-size="26" fill="{DIM}" text-anchor="end">github.com/EduardoBojer98</text>
</svg>
"""


if __name__ == "__main__":
    for name, lang, desc in REPOS:
        svg = OUT / f"{name}.svg"
        svg.write_text(card(name, lang, desc))
        subprocess.run(["rsvg-convert", "-w", "1280", "-h", "640", "-o", str(OUT / f"{name}.png"), str(svg)], check=True)
        svg.unlink()
    print("ok", sorted(p.name for p in OUT.glob("*.png")))
