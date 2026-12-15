"""Generate the profile header SVG (light + dark). Run: python scripts/build_svgs.py"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(text="#e6edf3", dim="#8b949e", accent="#3fb950"),
    "light": dict(text="#1f2328", dim="#59636e", accent="#1a7f37"),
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


if __name__ == "__main__":
    for mode, t in THEMES.items():
        (OUT / f"header-{mode}.svg").write_text(header(t))
    print("ok")
