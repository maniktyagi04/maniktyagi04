"""Generates assets/banner-dark.svg and assets/banner-light.svg.

Layout, gradients, animation and the dual-theme architecture are unchanged from the
template; only the branding (MT monogram, copy, stat cards) is different.

The rounded-square icon uses assets/logo.png (base64-embedded) when that file exists,
so a real logo can be dropped in at any time. Without it, a pure-SVG "MT / AI"
monogram is drawn, which needs no Pillow install.

Run: python3 scripts/build_banner.py   (Pillow only required if assets/logo.png exists)
"""
import base64
import io
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent

# ---- icon: embedded logo.png if present, otherwise the MT monogram -----------
LOGO = None
logo_path = root / "assets/logo.png"
if logo_path.exists():
    try:
        from PIL import Image

        im = Image.open(logo_path).convert("RGB").resize((200, 200), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        LOGO = base64.b64encode(buf.getvalue()).decode()
    except Exception as exc:  # Pillow missing or unreadable image -> monogram
        print(f"logo skipped ({exc}); drawing MT monogram")

if LOGO:
    ICON = (
        f'<image href="data:image/png;base64,{LOGO}" x="40" y="50" width="180" '
        f'height="180" clip-path="url(#r)"/>'
    )
else:
    ICON = (
        '<text class="mono" x="130" y="146" text-anchor="middle">MT</text>'
        '<text class="mono-sub" x="132" y="178" text-anchor="middle">AI</text>'
    )

NAME = "Manik Tyagi"
ARIA = "Manik Tyagi: AI Engineer building web, mobile and intelligent systems"

THEMES = {
    "dark": dict(
        bg1="#0a0612",
        bg2="#1a0f33",
        text="#ffffff",
        sub="#c9b8ee",
        chip="#ffffff14",
        chipb="#7a4fc4aa",
        glow="#7a4fc4",
        badge1="#241549",
        badge2="#0a0612",
    ),
    "light": dict(
        bg1="#faf7ff",
        bg2="#ebe1ff",
        text="#1b1033",
        sub="#5b3f99",
        chip="#7a4fc41a",
        chipb="#7a4fc4aa",
        glow="#b79af0",
        badge1="#2a1458",
        badge2="#120a24",
    ),
}

TAGLINES = [
    "AI Engineer",
    "Building Web, Mobile &amp; Intelligent Systems",
    "LLM &amp; Agents · Full-Stack · SaaS",
    "Shipping automation that gives people their time back",
]

STATS = [
    ("AI ENGINEER", "LLM &amp; AGENTS"),
    ("15+", "PROJECTS"),
    ("3+", "SAAS PLATFORMS"),
    ("FULL-STACK", "NEXT • FASTAPI"),
]


def build(name, t):
    tag = ""
    n = len(TAGLINES)
    dur = n * 3
    for i, s in enumerate(TAGLINES):
        tag += (
            f'<text class="tag{" t0" if i == 0 else ""}" x="250" y="168" '
            f'style="animation:cycle {dur}s infinite;animation-delay:{i * 3}s">{s}</text>\n'
        )

    chips = ""
    for i, (v, l) in enumerate(STATS):
        x = 250 + i * 175
        chips += f'''<g style="animation:rise .8s {0.4 + i * .12}s backwards"><rect x="{x}" y="205" width="160" height="58" rx="14" fill="{t['chip']}" stroke="{t['chipb']}"/>
<text x="{x + 80}" y="233" text-anchor="middle" class="num">{v}</text><text x="{x + 80}" y="252" text-anchor="middle" class="lab">{l}</text></g>\n'''

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="300" viewBox="0 0 1000 300" role="img" aria-label="{ARIA}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/></linearGradient>
<linearGradient id="badge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['badge1']}"/><stop offset="1" stop-color="{t['badge2']}"/></linearGradient>
<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#7a4fc4"><animate attributeName="stop-color" values="#7a4fc4;#ffc86b;#7a4fc4" dur="6s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#ffc86b"><animate attributeName="stop-color" values="#ffc86b;#7a4fc4;#ffc86b" dur="6s" repeatCount="indefinite"/></stop></linearGradient>
<radialGradient id="g1"><stop offset="0" stop-color="{t['glow']}" stop-opacity=".55"/><stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2"><stop offset="0" stop-color="#ffc86b" stop-opacity=".35"/><stop offset="1" stop-color="#ffc86b" stop-opacity="0"/></radialGradient>
<clipPath id="r"><rect x="40" y="50" width="180" height="180" rx="36"/></clipPath>
<clipPath id="c"><rect width="1000" height="300" rx="20"/></clipPath>
</defs>
<style>
text{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.name{{font-size:50px;font-weight:800;fill:url(#name)}}
.tag{{font-size:22px;font-weight:600;fill:{t["sub"]};opacity:0}}
.num{{font-size:22px;font-weight:800;fill:{t['text']}}}
.lab{{font-size:12px;fill:{t['sub']};letter-spacing:1px;text-transform:uppercase}}
.mono{{font-size:70px;font-weight:800;letter-spacing:2px;fill:#ffffff}}
.mono-sub{{font-size:17px;font-weight:700;letter-spacing:9px;fill:#ffc86b}}
@keyframes cycle{{0%{{opacity:0;transform:translateY(8px)}}4%,22%{{opacity:1;transform:none}}26%,100%{{opacity:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.t0{{opacity:1}}}}
</style>
<g clip-path="url(#c)">
<rect width="1000" height="300" fill="url(#bg)"/>
<circle cx="120" cy="140" r="220" fill="url(#g1)"><animate attributeName="cx" values="120;220;120" dur="9s" repeatCount="indefinite"/></circle>
<circle cx="900" cy="60" r="200" fill="url(#g2)"><animate attributeName="cy" values="60;140;60" dur="11s" repeatCount="indefinite"/></circle>
<g stroke="{t['glow']}" stroke-opacity=".12">{"".join(f'<line x1="{x}" y1="0" x2="{x}" y2="300"/>' for x in range(0, 1001, 50))}{"".join(f'<line x1="0" y1="{y}" x2="1000" y2="{y}"/>' for y in range(0, 301, 50))}</g>
<g style="animation:float 4s ease-in-out infinite"><rect x="40" y="50" width="180" height="180" rx="36" fill="url(#badge)"/>{ICON}
<rect x="40" y="50" width="180" height="180" rx="36" fill="none" stroke="#7a4fc4" stroke-width="2"/></g>
<text class="name" x="250" y="118" style="animation:rise .8s backwards">{NAME}</text>
{tag}{chips}
</g></svg>'''
    (root / f"assets/banner-{name}.svg").write_text(svg)


for k, v in THEMES.items():
    build(k, v)
print("ok")
