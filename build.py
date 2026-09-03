#!/usr/bin/env python3
"""Static-site generator for Global App Charts. Reads charts.json (written
by fetch.py) and emits docs/: a home page, one page per country (top-free +
top-paid), and a "trending abroad" page highlighting apps big in another
country with no strong US presence -- a classic port-it-to-the-US signal.
Stdlib only. Designed to be re-run daily (fetch.py then build.py) by a
launchd job so the site content itself is a live, refreshing artifact
instead of a one-time snapshot.
"""
from __future__ import annotations

import html
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "charts.json"
OUT_DIR = HERE / "docs"
BASE_URL = "https://jgoodnight318.github.io/global-app-charts"

FLAGS = {
    "us": "🇺🇸", "gb": "🇬🇧", "de": "🇩🇪", "jp": "🇯🇵", "kr": "🇰🇷",
    "br": "🇧🇷", "in": "🇮🇳", "mx": "🇲🇽", "id": "🇮🇩", "ng": "🇳🇬",
    "fr": "🇫🇷", "ca": "🇨🇦",
}


def esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


STYLE = """
:root{--fg:#1a1a1a;--muted:#5a5a5a;--bg:#fff;--accent:#0b5fff;--line:#e3e3e3;--card:#f7f8fa}
@media (prefers-color-scheme:dark){:root{--fg:#eaeaea;--muted:#a3a3a3;--bg:#121212;--accent:#6ea8ff;--line:#2a2a2a;--card:#1b1b1b}}
*{box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;max-width:900px;margin:0 auto;padding:0 18px 60px;line-height:1.55;color:var(--fg);background:var(--bg)}
header.site{padding:22px 0 10px;border-bottom:1px solid var(--line);margin-bottom:22px}
header.site a.brand{font-weight:700;font-size:19px;color:var(--fg);text-decoration:none}
header.site nav{margin-top:8px;font-size:14px}
header.site nav a{color:var(--muted);text-decoration:none;margin-right:14px}
header.site nav a:hover{color:var(--accent)}
h1{font-size:26px;margin:0 0 6px}
h2{font-size:19px;margin:28px 0 10px}
p.tagline{color:var(--muted);margin-top:0}
a{color:var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}
.grid a{display:block;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;text-decoration:none;color:var(--fg);font-size:17px}
.grid a:hover{border-color:var(--accent)}
.flag{font-size:22px;margin-right:6px}
ol.chart{list-style:none;padding:0;counter-reset:rank}
ol.chart li{display:flex;align-items:center;gap:12px;border-bottom:1px solid var(--line);padding:10px 0}
ol.chart li .rank{font-weight:700;color:var(--muted);width:28px;text-align:right;flex:none}
ol.chart li img{width:44px;height:44px;border-radius:9px;flex:none;background:var(--card)}
ol.chart li .meta{flex:1;min-width:0}
ol.chart li .name{font-weight:600}
ol.chart li .artist{color:var(--muted);font-size:13px}
.badge{display:inline-block;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:2px 8px;font-size:12px;color:var(--muted)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:24px}
@media (max-width:640px){.cols{grid-template-columns:1fr}}
.disclaimer{font-size:13px;color:var(--muted);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:18px 0}
footer{margin-top:50px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}
footer a{color:var(--muted)}
"""


def page(title: str, description: str, depth: int, body: str, canonical_path: str) -> str:
    root = "./" if depth == 0 else "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{BASE_URL}/{canonical_path}">
<link rel="stylesheet" href="{root}assets/style.css">
</head>
<body>
<header class="site">
<a class="brand" href="{root}index.html">Global App Charts</a>
<nav>
<a href="{root}index.html">Home</a>
<a href="{root}trending-abroad.html">Trending abroad</a>
<a href="{root}about.html">About</a>
</nav>
</header>
{body}
<footer>
Source: Apple's official top-charts feed (rss.marketingtools.apple.com), refreshed
daily. Independent tracker, not affiliated with Apple. <a href="{root}about.html">About</a>
</footer>
</body>
</html>
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def chart_list(apps: list[dict]) -> str:
    items = []
    for a in apps[:25]:
        img = f'<img src="{esc(a.get("artwork"))}" alt="" loading="lazy">' if a.get("artwork") else '<div style="width:44px;height:44px"></div>'
        items.append(f"""<li>
<span class="rank">{a['rank']}</span>
{img}
<span class="meta"><span class="name">{esc(a.get('name'))}</span><br><span class="artist">{esc(a.get('artist'))}</span></span>
</li>""")
    return "\n".join(items)


def main() -> None:
    snapshot = json.loads(DATA_FILE.read_text())
    countries = snapshot["countries"]
    charts = snapshot["charts"]
    abroad_only = snapshot["abroad_only"]
    generated_at = snapshot["generated_at"][:10]

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)
    (OUT_DIR / "assets").mkdir()
    write(OUT_DIR / "assets" / "style.css", STYLE)

    all_paths = []

    # -- home --
    grid = "\n".join(
        f'<a href="country/{code}.html"><span class="flag">{FLAGS.get(code,"")}</span>{esc(name)}</a>'
        for code, name in countries.items()
    )
    body = f"""
<h1>Global App Charts</h1>
<p class="tagline">Top-free and top-paid iOS app charts across {len(countries)} countries, refreshed daily. See what's #1 somewhere you're not looking.</p>
<div class="grid">
{grid}
</div>
<h2>Also see</h2>
<p><a href="trending-abroad.html">Apps trending abroad with no strong US presence →</a> — the classic "port it" signal.</p>
"""
    write(OUT_DIR / "index.html", page(
        f"Global App Charts — Top Apps in {len(countries)} Countries, Updated Daily",
        f"Live top-free and top-paid iOS app store charts for {len(countries)} countries, refreshed daily.",
        0, body, "index.html"))
    all_paths.append("index.html")

    # -- per-country pages --
    for code, name in countries.items():
        free = charts.get(code, {}).get("top-free", [])
        paid = charts.get(code, {}).get("top-paid", [])
        body = f"""
<h1><span class="flag">{FLAGS.get(code,"")}</span>{esc(name)} App Charts</h1>
<p class="tagline">Top iOS apps in {esc(name)}, updated {generated_at}.</p>
<div class="cols">
<div><h2>Top Free</h2><ol class="chart">{chart_list(free)}</ol></div>
<div><h2>Top Paid</h2><ol class="chart">{chart_list(paid)}</ol></div>
</div>
"""
        rel = f"country/{code}.html"
        write(OUT_DIR / rel, page(
            f"Top Apps in {name} Today ({generated_at}) | Global App Charts",
            f"Live top-free and top-paid iOS app charts for {name}, updated {generated_at}.",
            1, body, rel))
        all_paths.append(rel)

    # -- trending abroad --
    sections = []
    for code, apps in abroad_only.items():
        name = countries.get(code, code)
        items = "\n".join(
            f'<li><span class="meta"><span class="name">{esc(a.get("name"))}</span> <span class="badge">#{a["rank"]} in {esc(name)}</span><br><span class="artist">{esc(a.get("artist"))}</span></span></li>'
            for a in apps
        )
        sections.append(f'<h2><span class="flag">{FLAGS.get(code,"")}</span>{esc(name)}</h2><ul class="chart">{items}</ul>')
    body = f"""
<h1>Trending Abroad, Quiet in the US</h1>
<p class="tagline">Apps in another country's top-free chart with no matching app in the US top-free chart —
a signal worth a look if you're scouting what to build or bring to a new market. Updated {generated_at}.</p>
{"".join(sections)}
"""
    write(OUT_DIR / "trending-abroad.html", page(
        f"Apps Trending Abroad, Not in the US ({generated_at}) | Global App Charts",
        "Apps popular in another country's top-free chart with no US equivalent yet — a market-gap signal, updated daily.",
        0, body, "trending-abroad.html"))
    all_paths.append("trending-abroad.html")

    # -- about --
    body = """
<h1>About Global App Charts</h1>
<p>An independent, automatically-refreshed tracker of Apple's official
top-free and top-paid app charts across a dozen countries, plus a
"trending abroad" view highlighting apps popular elsewhere with no strong
US equivalent yet.</p>
<h2>Data source</h2>
<p>Apple publishes a free, public, keyless JSON feed of its charts at
<code>rss.marketingtools.apple.com</code>. This site fetches it on a
schedule and republishes it in a friendlier, comparative layout. Not
affiliated with Apple.</p>
<h2>Corrections / requests</h2>
<p>Want another country added? Open an issue on the
<a href="https://github.com/jgoodnight318/global-app-charts" rel="nofollow noopener" target="_blank">GitHub repo</a>.</p>
"""
    write(OUT_DIR / "about.html", page(
        "About Global App Charts",
        "How Global App Charts is built, its data source, and how to request another country.",
        0, body, "about.html"))
    all_paths.append("about.html")

    # -- sitemap + robots --
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = "\n".join(f"<url><loc>{BASE_URL}/{p}</loc><lastmod>{now}</lastmod></url>" for p in all_paths)
    write(OUT_DIR / "sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write(OUT_DIR / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
    write(OUT_DIR / ".nojekyll", "")

    print(f"wrote {len(all_paths)} pages")


if __name__ == "__main__":
    main()
