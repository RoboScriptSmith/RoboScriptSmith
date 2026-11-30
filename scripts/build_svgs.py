"""Build every SVG used by the profile README.

    python scripts/build_svgs.py

Outputs: banner.svg, tech-stack.svg, projects/<slug>.svg
Edit the CONFIG section below (text, pills, tiles, projects), then re-run.
Brand icons come from scripts/icons.json (simple-icons, CC0). OpenAI and AWS
are not in simple-icons, so they render as plain monograms.
"""
import json
import os
import textwrap
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = json.load(open(os.path.join(ROOT, "scripts", "icons.json"), encoding="utf-8"))["icons"]

# ----------------------------------------------------------------- CONFIG ---
PURPLE, PURPLE_TXT, BLUE, TEAL = "#8b5cf6", "#a78bfa", "#60a5fa", "#2dd4bf"
BG, CARD, BORDER, TEXT, MUTED = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#9da7b3"

NAME = "Aditya Saini"
TITLE = "AI Engineer | Agentic AI | Backend Systems"
SUMMARY = ["I build intelligent AI applications, agentic workflows, and scalable",
           "backend systems using LLMs, LangGraph, and modern Python tools."]
HERO_PILLS = ["python", "fastapi", "langchain", "langgraph", "OpenAI", "postgresql", "docker", "AWS"]
STACK_TILES = ["python", "fastapi", "langchain", "langgraph", "OpenAI", "nodedotjs",
               "postgresql", "redis", "docker", "AWS", "git", "react"]
MONOGRAMS = {"OpenAI": ("OAI", "#e6edf3"), "AWS": ("AWS", "#ff9900"), "LinkedIn": ("in", "#60a5fa")}

# Section title bars: file slug -> (title, right-hand caption, glyph, accent)
SECTIONS = {
    "projects": ("Featured Projects", "selected public repositories", "grid", PURPLE_TXT),
    "stack": ("Tech Stack & GitHub Stats", "tools I work with · live stats", "layers", BLUE),
    "activity": ("Contributions", "past 12 months", "bars", TEAL),
    "about": ("About Me", "focus · build · background", "user", PURPLE_TXT),
    "contact": ("Get in Touch", "website · linkedin · youtube", "mail", BLUE),
}

# About cards: (slug, label, accent, text). TODO: add a "Learning now" card once you decide what to list.
ABOUT = [
    ("focus", "CURRENT FOCUS", PURPLE_TXT,
     "Agentic AI with LangChain and LangGraph: multi-step LLM workflows and RAG pipelines."),
    ("build", "WHAT I BUILD", BLUE,
     "Python and FastAPI backends that serve ML and LLM features, with React or Streamlit UIs."),
    ("background", "BACKGROUND", TEAL,
     "Deep-learning and ML apps: CNN image classifiers, audio models and health prediction."),
]

# Contact buttons: (slug, icon key, label, value)
CONTACT = [
    ("website", "globe", "Website", "adityasaini.dev"),
    ("linkedin", "LinkedIn", "LinkedIn", "adityasaini850"),
    ("youtube", "youtube", "YouTube", "@cyberguardai"),
]

# Real repos only. Descriptions were written from each repo's code.
PROJECTS = [
    ("potato-disease-classifier", "Potato Disease Classifier",
     "CNN that detects potato leaf disease, served through FastAPI with a React upload UI.",
     ["TensorFlow", "FastAPI", "React"]),
    ("multi-disease-prediction", "Multi-Disease Prediction",
     "Streamlit app that predicts diabetes, heart disease and Parkinson's. Live demo online.",
     ["Python", "scikit-learn", "Streamlit"]),
    ("health-chatbot", "Health Suggestion Chatbot",
     "Medical Q&A chatbot that streams Gemini Pro answers into a Streamlit chat UI.",
     ["Python", "Gemini", "Streamlit"]),
    ("music-genre-classifier", "Music Genre Classifier",
     "Genre classification from librosa audio features with TensorFlow, served by Flask.",
     ["TensorFlow", "librosa", "Flask"]),
    ("review-scraper", "Product Review Scraper",
     "Flask app that scrapes Flipkart product reviews with BeautifulSoup into MongoDB.",
     ["Flask", "BeautifulSoup", "MongoDB"]),
    ("fitness-assistant", "Fitness Assistant",
     "Flask fitness tracker with user sessions, SQLite storage and a simulated IoT feed.",
     ["Flask", "SQLite", "IoT"]),
]
# ---------------------------------------------------------------------------

SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,Menlo,monospace"
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted([_lum(a), _lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def on_dark(hex_color, bg=CARD, target=3.0):
    """Lighten a brand colour until it reaches 3:1 (non-text contrast) on the tile."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    t = 0.0
    while True:
        mix = lambda v: round(v + (255 - v) * t)
        out = "#%02x%02x%02x" % (mix(r), mix(g), mix(b))
        if contrast(out, bg) >= target or t >= 1:
            return out
        t += 0.05


def label(key):
    return ICONS[key]["title"] if key in ICONS else key


def icon(key, x, y, size):
    """Brand glyph (or monogram) in a size x size box at (x, y)."""
    if key in ICONS:
        i = ICONS[key]
        return (f'<g transform="translate({x} {y}) scale({size / 24:.4f})">'
                f'<path d="{i["path"]}" fill="{on_dark(i["hex"])}"/></g>')
    text, color = MONOGRAMS[key]
    fs = size * (0.42 if len(text) > 2 else 0.5)
    return (f'<rect x="{x + .75}" y="{y + .75}" width="{size - 1.5}" height="{size - 1.5}" rx="{size * .24:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<text x="{x + size / 2}" y="{y + size / 2 + fs * .36:.1f}" font-size="{fs:.1f}" font-weight="800" '
            f'text-anchor="middle" fill="{color}" font-family="{SANS}">{text}</text>')


def text_w(s, size, k=0.54):
    return len(s) * size * k


def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"{rel}: {len(content.encode())} bytes")


# ------------------------------------------------------------------ banner ---
def banner():
    W, H = 1100, 330
    pills, x = [], 64
    for n, key in enumerate(HERO_PILLS):
        name = label(key)
        w = 13 + 18 + 8 + text_w(name, 14, .56) + 13
        pills.append(
            f'<g class="fade" style="animation-delay:{.5 + n * .07:.2f}s">'
            f'<rect x="{x:.0f}" y="252" width="{w:.0f}" height="40" rx="20" fill="{CARD}" stroke="{BORDER}"/>'
            f'{icon(key, round(x) + 13, 263, 18)}'
            f'<text x="{x + 39:.0f}" y="277" font-size="14" font-weight="600" fill="{TEXT}">{escape(name)}</text></g>')
        x += w + 9
    assert x < W - 30, f"hero pills overflow ({x:.0f}px)"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Hi, I'm {NAME}. {TITLE}</title>
  <desc id="d">{escape(" ".join(SUMMARY))} Core tools: {", ".join(label(k) for k in HERO_PILLS)}.</desc>
  <defs>
    <linearGradient id="name" x1="240" y1="0" x2="560" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{PURPLE_TXT}"/><stop offset=".55" stop-color="#c4b5fd"/><stop offset="1" stop-color="{BLUE}"/>
    </linearGradient>
    <linearGradient id="bar" x1="0" y1="0" x2="3300" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{PURPLE}"/><stop offset=".1667" stop-color="{BLUE}"/><stop offset=".3333" stop-color="{TEAL}"/>
      <stop offset=".5" stop-color="{PURPLE}"/><stop offset=".6667" stop-color="{BLUE}"/><stop offset=".8333" stop-color="{TEAL}"/>
      <stop offset="1" stop-color="{PURPLE}"/>
    </linearGradient>
    <linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#5b3fd1"/></linearGradient>
    <linearGradient id="bot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ddd6fe"/><stop offset="1" stop-color="#8b7cf0"/></linearGradient>
    <linearGradient id="screen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1a4d"/><stop offset="1" stop-color="#120f33"/></linearGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{BORDER}"/></pattern>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <style>
      text{{font-family:{SANS}}}
      .mono{{font-family:{MONO}}}
      .glow{{animation:glow 6s ease-in-out infinite}}.glow2{{animation:glow 6s ease-in-out -3s infinite}}
      @keyframes glow{{0%,100%{{opacity:.2}}50%{{opacity:.36}}}}
      .slide{{animation:slide 6s linear infinite}}
      @keyframes slide{{to{{transform:translateX(-1100px)}}}}
      .float{{animation:float 6s ease-in-out infinite}}.float2{{animation:float 5s ease-in-out -2s infinite}}
      @keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
      .pulse{{animation:pulse 3s ease-in-out infinite}}
      @keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:.75}}}}
      .eye{{transform-box:fill-box;transform-origin:center;animation:eye 5s ease-in-out infinite}}
      @keyframes eye{{0%,92%,100%{{transform:scaleY(1)}}96%{{transform:scaleY(.15)}}}}
      .type{{animation:type 6s ease-in-out infinite}}
      @keyframes type{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
      .cursor{{animation:blink 1.1s steps(1) infinite}}
      @keyframes blink{{50%{{opacity:0}}}}
      .fade{{opacity:0;animation:fade .8s ease-out forwards}}
      @keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
      @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.fade{{opacity:1}}}}
    </style>
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#dots)" opacity=".5"/>
    <circle class="glow" cx="930" cy="110" r="170" fill="{PURPLE}" filter="url(#blur)"/>
    <circle class="glow2" cx="1060" cy="320" r="130" fill="{TEAL}" filter="url(#blur)"/>
    <circle class="glow2" cx="80" cy="10" r="120" fill="{BLUE}" filter="url(#blur)" opacity=".16"/>
    <g class="slide"><rect width="3300" height="3" fill="url(#bar)"/></g>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{BORDER}"/>

  <!-- Hero text -->
  <text class="mono fade" x="64" y="48" font-size="14" fill="#8b949e">~/RoboScriptSmith <tspan fill="{TEAL}" font-weight="700">$ whoami</tspan></text>
  <rect class="cursor" x="288" y="36" width="8" height="15" rx="1" fill="{TEAL}"/>
  <text class="fade" style="animation-delay:.1s" x="62" y="108" font-size="46" font-weight="800" fill="{TEXT}" letter-spacing="-.5">Hi, I’m <tspan fill="url(#name)">{NAME}</tspan> <tspan font-size="40">👋</tspan></text>
  <text class="fade" style="animation-delay:.2s" x="64" y="150" font-size="22" font-weight="600" fill="{TEXT}">{escape(TITLE)}</text>
  <text class="fade" style="animation-delay:.3s" x="64" y="190" font-size="17.5" fill="{MUTED}">{escape(SUMMARY[0])}</text>
  <text class="fade" style="animation-delay:.35s" x="64" y="215" font-size="17.5" fill="{MUTED}">{escape(SUMMARY[1])}</text>

  {"".join(pills)}

  <!-- Illustration: laptop with AI chip, floating code panel, robot -->
  <g class="float2">
    <rect x="950" y="26" width="112" height="92" rx="10" fill="#151a38" stroke="{BLUE}" stroke-opacity=".7"/>
    <rect x="964" y="42" width="54" height="6" rx="3" fill="{BLUE}" opacity=".8"/>
    <rect x="964" y="56" width="80" height="6" rx="3" fill="#30363d"/>
    <rect x="964" y="70" width="66" height="6" rx="3" fill="{TEAL}" opacity=".7"/>
    <rect x="964" y="84" width="74" height="6" rx="3" fill="#30363d"/>
    <rect class="cursor" x="964" y="98" width="20" height="6" rx="3" fill="{PURPLE_TXT}"/>
  </g>
  <g class="float">
    <rect x="836" y="62" width="196" height="126" rx="10" fill="url(#screen)" stroke="{PURPLE}" stroke-width="1.5"/>
    <g class="type">
      <rect x="852" y="80" width="46" height="5" rx="2.5" fill="{PURPLE_TXT}"/>
      <rect x="852" y="93" width="30" height="5" rx="2.5" fill="{BLUE}"/>
      <rect x="852" y="106" width="40" height="5" rx="2.5" fill="#3d4466"/>
      <rect x="852" y="119" width="24" height="5" rx="2.5" fill="{TEAL}"/>
      <rect x="852" y="132" width="44" height="5" rx="2.5" fill="#3d4466"/>
      <rect x="852" y="145" width="34" height="5" rx="2.5" fill="{PURPLE_TXT}"/>
      <rect x="852" y="158" width="20" height="5" rx="2.5" fill="#3d4466"/>
    </g>
    <rect class="pulse" x="924" y="88" width="76" height="76" rx="16" fill="{PURPLE}" filter="url(#soft)"/>
    <rect x="928" y="92" width="68" height="68" rx="14" fill="url(#chip)" stroke="#c4b5fd" stroke-width="1.2"/>
    <text x="962" y="135" font-size="28" font-weight="800" text-anchor="middle" fill="#ffffff">AI</text>
    <path d="M816 190 H1052 L1070 208 Q1071 212 1066 212 H802 Q797 212 798 208 Z" fill="#2a2558" stroke="{PURPLE}" stroke-opacity=".6"/>
    <rect x="910" y="192" width="48" height="5" rx="2.5" fill="#1a1740"/>
  </g>
  <g class="float2">
    <line x1="774" y1="114" x2="774" y2="124" stroke="#c4b5fd" stroke-width="2"/>
    <circle class="pulse" cx="774" cy="111" r="4.5" fill="{TEAL}"/>
    <rect x="744" y="124" width="60" height="48" rx="15" fill="url(#bot)"/>
    <rect x="752" y="136" width="44" height="24" rx="10" fill="{BG}"/>
    <rect class="eye" x="760" y="143" width="9" height="10" rx="4.5" fill="{TEAL}"/>
    <rect class="eye" x="779" y="143" width="9" height="10" rx="4.5" fill="{TEAL}"/>
    <rect x="754" y="176" width="40" height="24" rx="9" fill="#7c6ce6"/>
    <circle cx="774" cy="188" r="4" fill="#ddd6fe"/>
  </g>
</svg>
'''


# -------------------------------------------------------------- tech stack ---
def tech_stack():
    # Panel sized so that, rendered 433px wide in the README, it is 170px tall:
    # the same height as the GitHub stats card beside it (467x195 rendered 407px wide).
    W, H, pad, top, gap, cols = 692, 272, 24, 58, 10, 6
    rows = -(-len(STACK_TILES) // cols)
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    th = (H - top - pad + 6 - (rows - 1) * gap) / rows
    tiles = []
    for n, key in enumerate(STACK_TILES):
        x = pad + (n % cols) * (tw + gap)
        y = top + (n // cols) * (th + gap)
        tiles.append(
            f'<g transform="translate({x:.1f} {y:.1f})">'
            f'<rect width="{tw:.1f}" height="{th:.1f}" rx="12" fill="{CARD}" stroke="{BORDER}"/>'
            f'<rect class="ring" style="animation-delay:-{n * .45:.2f}s" x=".75" y=".75" width="{tw - 1.5:.1f}" height="{th - 1.5:.1f}" '
            f'rx="11.5" fill="none" stroke="{PURPLE}" stroke-width="1.5"/>'
            f'{icon(key, tw / 2 - 17, 15, 34)}'
            f'<text x="{tw / 2:.1f}" y="{th - 16:.1f}" font-size="14.5" font-weight="600" text-anchor="middle" fill="{TEXT}">{escape(label(key))}</text></g>')
    tiles.insert(0, f'<rect x=".7" y=".7" width="{W - 1.4}" height="{H - 1.4}" rx="17" fill="{BG}" stroke="{BORDER}" stroke-width="1.4"/>'
                    f'<text x="{pad + 2}" y="38" font-size="20" font-weight="600" fill="{PURPLE_TXT}">Tech Stack</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Tech stack</title>
  <desc id="d">{", ".join(label(k) for k in STACK_TILES)}.</desc>
  <style>
    text{{font-family:{SANS}}}
    .ring{{stroke-opacity:0;animation:ring 5.4s ease-in-out infinite}}
    @keyframes ring{{0%,100%{{stroke-opacity:0}}50%{{stroke-opacity:.7}}}}
    {REDUCED}
  </style>
  {"".join(tiles)}
</svg>
'''


# ----------------------------------------------------------- project card ---
BOOK = ("M3 2.5A1.5 1.5 0 0 1 4.5 1h8a.5.5 0 0 1 .5.5v11a.5.5 0 0 1-.5.5H11v-1h1V2H4.5a.5.5 0 0 0-.5.5v8.55"
        "A1.5 1.5 0 0 1 4.5 11H8v1H4.5a.5.5 0 0 0 0 1H8v1H4.5A1.5 1.5 0 0 1 3 12.5Zm6 9.5h2v3.2l-1-.75-1 .75Z")


def card(title, desc, tags):
    W, H = 320, 150
    lines = textwrap.wrap(desc, 44)
    assert len(lines) <= 2, f"description too long for card: {desc}"
    pills, x = [], 16
    for t in tags:
        w = text_w(t, 12, .6) + 22
        pills.append(f'<rect x="{x}" y="108" width="{w:.0f}" height="26" rx="13" fill="{BG}" stroke="{BORDER}"/>'
                     f'<text x="{x + w / 2:.1f}" y="125.5" font-size="12" text-anchor="middle" fill="#c9d1d9">{escape(t)}</text>')
        x += w + 8
    assert x < W, f"tags overflow card: {tags}"
    body = "".join(f'<text x="16" y="{62 + i * 20}" font-size="13.5" fill="{MUTED}">{escape(l)}</text>'
                   for i, l in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">{escape(title)}</title>
  <desc id="d">{escape(desc)} Tags: {", ".join(tags)}.</desc>
  <style>text{{font-family:{SANS}}}</style>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{CARD}" stroke="{BORDER}"/>
  <path d="{BOOK}" fill="#8b949e" transform="translate(14 17) scale(1.05)"/>
  <text x="38" y="31" font-size="16" font-weight="700" fill="{BLUE}">{escape(title)}</text>
  <path d="M292 22 L302 22 L302 32 M302 22 L291 33" fill="none" stroke="#8b949e" stroke-width="1.6" stroke-linecap="round"/>
  {body}
  {"".join(pills)}
</svg>
'''


# --------------------------------------------------------- section header ---
GLYPHS = {
    "grid": '<rect x="1" y="1" width="8" height="8" rx="2"/><rect x="11" y="1" width="8" height="8" rx="2"/>'
            '<rect x="1" y="11" width="8" height="8" rx="2"/><rect x="11" y="11" width="8" height="8" rx="2"/>',
    "layers": '<path d="M10 1.5 19 6 10 10.5 1 6Z"/><path d="M1 10 10 14.5 19 10"/><path d="M1 14 10 18.5 19 14"/>',
    "bars": '<path d="M2 18.5h16"/><rect x="3" y="10" width="3.5" height="6" rx="1"/>'
            '<rect x="8.25" y="5" width="3.5" height="11" rx="1"/><rect x="13.5" y="1.5" width="3.5" height="14.5" rx="1"/>',
    "user": '<circle cx="10" cy="6" r="4"/><path d="M2 19c.8-4.2 4-6.5 8-6.5s7.2 2.3 8 6.5"/>',
    "mail": '<rect x="1" y="3.5" width="18" height="13" rx="2.5"/><path d="m2 5 8 6 8-6"/>',
    "globe": '<circle cx="10" cy="10" r="8.5"/><ellipse cx="10" cy="10" rx="3.8" ry="8.5"/><path d="M1.5 10h17"/>',
}


def glyph(name, x, y, color, size=20):
    return (f'<g transform="translate({x} {y}) scale({size / 20})" fill="none" stroke="{color}" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</g>')


def header(title, caption, gname, accent):
    W, H = 846, 60
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{escape(title)}</title>
  <defs>
    <linearGradient id="u" x1="0" x2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></linearGradient>
    <linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <style>
      text{{font-family:{SANS}}}
      .sweep{{animation:sweep 6s ease-in-out infinite}}
      @keyframes sweep{{0%{{transform:translateX(-140px);opacity:0}}15%{{opacity:1}}55%{{transform:translateX(420px);opacity:0}}100%{{transform:translateX(420px);opacity:0}}}}
      {REDUCED}
    </style>
  </defs>
  <rect x=".75" y="4.75" width="42.5" height="42.5" rx="11" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5"/>
  {glyph(gname, 12, 16, accent)}
  <text x="60" y="36" font-size="26" font-weight="700" fill="{TEXT}" letter-spacing="-.3">{escape(title)}</text>
  <text x="{W}" y="34" font-size="13" text-anchor="end" fill="#8b949e" font-family="{MONO}">{escape(caption)}</text>
  <rect y="58" width="{W}" height="1" fill="{BORDER}"/>
  <rect y="57.5" width="360" height="2" rx="1" fill="url(#u)"/>
  <rect class="sweep" y="57.5" width="120" height="2" fill="url(#s)"/>
</svg>
'''


# ------------------------------------------------------- about / contact ---
def about_card(label_text, accent, text):
    W, H = 320, 150
    lines = textwrap.wrap(text, 38)
    assert len(lines) <= 3, f"about text too long: {text}"
    body = "".join(f'<text x="18" y="{70 + i * 22}" font-size="15" fill="#c9d1d9">{escape(l)}</text>'
                   for i, l in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">{escape(label_text.title())}</title>
  <desc id="d">{escape(text)}</desc>
  <style>text{{font-family:{SANS}}}</style>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{CARD}" stroke="{BORDER}"/>
  <rect x="18" y="20" width="4" height="18" rx="2" fill="{accent}"/>
  <text x="30" y="34" font-size="12.5" font-weight="700" letter-spacing="1.2" fill="{accent}" font-family="{MONO}">{escape(label_text)}</text>
  {body}
</svg>
'''


def contact_button(key, label_text, value):
    W, H = 320, 64
    ic = glyph("globe", 22, 22, PURPLE_TXT) if key == "globe" else icon(key, 22, 22, 20)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{escape(label_text)}: {escape(value)}</title>
  <style>text{{font-family:{SANS}}}</style>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{CARD}" stroke="{BORDER}"/>
  <rect x="12.5" y="12.5" width="39" height="39" rx="10" fill="{BG}" stroke="{BORDER}"/>
  {ic}
  <text x="66" y="27" font-size="11.5" letter-spacing="1" fill="#8b949e" font-family="{MONO}">{escape(label_text.upper())}</text>
  <text x="66" y="47" font-size="16" font-weight="700" fill="{TEXT}">{escape(value)}</text>
  <path d="M292 27 L302 27 L302 37 M302 27 L291 38" fill="none" stroke="#8b949e" stroke-width="1.6" stroke-linecap="round"/>
</svg>
'''


if __name__ == "__main__":
    write("banner.svg", banner())
    write("tech-stack.svg", tech_stack())
    for slug, title, desc, tags in PROJECTS:
        write(f"projects/{slug}.svg", card(title, desc, tags))
    for slug, (title, caption, gname, accent) in SECTIONS.items():
        write(f"sections/{slug}.svg", header(title, caption, gname, accent))
    for slug, label_text, accent, text in ABOUT:
        write(f"about/{slug}.svg", about_card(label_text, accent, text))
    for slug, key, label_text, value in CONTACT:
        write(f"contact/{slug}.svg", contact_button(key, label_text, value))
