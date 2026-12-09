"""Draws the profile card (card/dark.svg and card/light.svg) in the style of a neofetch printout.
The fixed lines are below; the GitHub numbers are fetched each time this runs.  Standard library only.
"""
import json, os, urllib.request
from datetime import date
from html import escape

USER = "titan007-A"
WIDTH = 60                      # characters in the right-hand column
RAMP = " .:;itfLCG08@"            # must match make_ascii.py

def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-card"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

def stats():
    user = api(f"users/{USER}")
    repos = [r for r in api(f"users/{USER}/repos?per_page=100") if not r["fork"]]
    commits = api(f"search/commits?q=author:{USER}&per_page=1")["total_count"]
    y, m, d = map(int, user["created_at"][:10].split("-"))
    today = date.today()
    months = (today.year - y) * 12 + today.month - m - (today.day < d)
    return {"repos": len(repos), "stars": sum(r["stargazers_count"] for r in repos), "followers": user["followers"],
            "commits": commits, "age": f"{months // 12} years, {months % 12} months"}

def lines(s):
    return [
        ("title", "siddhant@github"),
        ("kv", "OS", "Windows, WSL2 (Ubuntu)"),
        ("kv", "On GitHub", s["age"]),
        ("kv", "Studying", "B.Tech Computer Science, MJPRU (2024-2028)"),
        ("kv", "Building", "an AI video editor that checks its own cuts"),
        ("kv", "Learning", "what makes model inference fast"),
        ("gap",),
        ("kv", "Languages.Code", "Python, TypeScript, JavaScript, SQL"),
        ("kv", "Languages.Real", "Hindi, English"),
        ("kv", "ML", "PyTorch, scikit-learn, YOLO, Whisper"),
        ("kv", "Web", "FastAPI, React, Next.js, Three.js"),
        ("kv", "Tools", "Git, Linux, FFmpeg, Vercel"),
        ("gap",),
        ("head", "Contact"),
        ("kv", "Portfolio", "siddhant-shukla-zeta.vercel.app"),
        ("kv", "GitHub", f"github.com/{USER}"),
        ("kv", "Open to", "internships and freelance work"),
        ("gap",),
        ("head", "GitHub Stats"),
        ("kv2", "Repos", str(s["repos"]), "Stars", str(s["stars"])),
        ("kv2", "Commits", f"{s['commits']:,}", "Followers", str(s["followers"])),
    ]

THEMES = {
    "dark": {"bg": "#161b22", "border": "#30363d", "text": "#c9d1d9", "key": "#ffa657", "value": "#a5d6ff", "dots": "#484f58", "art": "#c9d1d9"},
    "light": {"bg": "#f6f8fa", "border": "#d0d7de", "text": "#24292f", "key": "#953800", "value": "#0a3069", "dots": "#afb8c1", "art": "#24292f"},
}

def render(theme, art, rows):
    c, size, step, left, right = THEMES[theme], 14, 19, 22, 430
    span = lambda cls, text: f'<tspan class="{cls}">{escape(text)}</tspan>'
    out = []
    for kind, *rest in rows:
        if kind == "gap":
            out.append(span("d", "."))
        elif kind == "title":
            out.append(span("t", rest[0]) + span("d", " " + "─" * (WIDTH - len(rest[0]) - 1)))
        elif kind == "head":
            out.append(span("d", "- ") + span("t", rest[0]) + span("d", " " + "─" * (WIDTH - len(rest[0]) - 3)))
        elif kind == "kv":
            key, value = rest
            out.append(span("d", ". ") + span("k", key + ":") + span("d", " " + "." * max(2, WIDTH - len(key) - len(value) - 5) + " ") + span("v", value))
        else:
            k1, v1, k2, v2 = rest
            half = WIDTH // 2 - 2
            cell = lambda k, v, w: span("k", k + ":") + span("d", " " + "." * max(2, w - len(k) - len(v) - 3) + " ") + span("v", v)
            out.append(span("d", ". ") + cell(k1, v1, half) + span("d", " | ") + cell(k2, v2, WIDTH - half - 5))
    # ascii.txt is written for a light page (dense letters = dark). On the dark card the ramp is flipped,
    # so dark parts of the photo stay dark there too.
    if theme == "dark":
        art = [row.ljust(max(map(len, art))).translate(str.maketrans(RAMP, RAMP[::-1])) for row in art]
    cols = max(len(r) for r in art)
    asize = min(size, 385 / (cols * 0.6)); astep = asize * 1.2
    height = round(max(len(out) * step, len(art) * astep) + 44)
    y = lambda i, n: (height - n * step) / 2 + size + i * step
    top = (height - len(art) * astep) / 2 + asize
    art_svg = "".join(f'<tspan x="{left}" y="{top + i * astep:.1f}">{escape(row)}</tspan>' for i, row in enumerate(art))
    info_svg = "".join(f'<tspan x="{right}" y="{y(i, len(out)):.0f}">{row}</tspan>' for i, row in enumerate(out))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="Siddhant Shukla: profile summary and GitHub stats">
<style>
text {{ font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", Menlo, monospace; font-size: {size}px; white-space: pre; fill: {c["text"]}; }}
.a {{ fill: {c["art"]}; }} .t {{ fill: {c["text"]}; font-weight: 700; }} .k {{ fill: {c["key"]}; }} .v {{ fill: {c["value"]}; }} .d {{ fill: {c["dots"]}; }}
</style>
<rect x="0.5" y="0.5" width="949" height="{height - 1}" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>
<text class="a" xml:space="preserve" style="font-size:{asize:.2f}px">{art_svg}</text>
<text xml:space="preserve">{info_svg}</text>
</svg>
'''

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    art = open(os.path.join(here, "ascii.txt")).read().rstrip("\n").split("\n")
    rows = lines(stats())
    for theme in THEMES:
        open(os.path.join(here, f"{theme}.svg"), "w").write(render(theme, art, rows))
    print("wrote", ", ".join(f"card/{t}.svg" for t in THEMES))
