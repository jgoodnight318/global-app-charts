#!/usr/bin/env python3
"""Fetches Apple's official, public, keyless top-charts RSS feed
(rss.marketingtools.apple.com) for a fixed list of countries and both
top-free/top-paid, and writes a normalized charts.json snapshot. Stdlib
only (urllib), no API key, no auth -- same data source horizon_scanner
already validated as live and stable (see
~/Projects/horizon_scanner/sources/app_stores.py).
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_FILE = HERE / "charts.json"

COUNTRIES = {
    "us": "United States", "gb": "United Kingdom", "de": "Germany",
    "jp": "Japan", "kr": "South Korea", "br": "Brazil", "in": "India",
    "mx": "Mexico", "id": "Indonesia", "ng": "Nigeria", "fr": "France",
    "ca": "Canada",
}
KINDS = ("top-free", "top-paid")
LIMIT = 25


def fetch_json(url: str, timeout: float = 12.0) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "global-app-charts/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    now = datetime.now(timezone.utc)
    charts: dict[str, dict[str, list[dict]]] = {}
    us_free_ids: set[str] = set()

    for code, name in COUNTRIES.items():
        charts[code] = {}
        for kind in KINDS:
            url = f"https://rss.marketingtools.apple.com/api/v2/{code}/apps/{kind}/{LIMIT}/apps.json"
            try:
                data = fetch_json(url)
            except (urllib.error.URLError, TimeoutError, ValueError) as e:
                print(f"WARN: {code}/{kind} failed: {e}")
                charts[code][kind] = []
                continue
            results = ((data or {}).get("feed") or {}).get("results") or []
            apps = [
                {
                    "rank": i + 1,
                    "name": r.get("name"),
                    "artist": r.get("artistName"),
                    "url": r.get("url"),
                    "id": r.get("id"),
                    "genre": (r.get("genres") or [{}])[0].get("name") if r.get("genres") else None,
                    "artwork": r.get("artworkUrl100"),
                }
                for i, r in enumerate(results)
            ]
            charts[code][kind] = apps
            if code == "us" and kind == "top-free":
                us_free_ids = {a["id"] for a in apps if a.get("id")}
            print(f"{code}/{kind}: {len(apps)} apps")

    # "trending abroad, no strong US presence" signal
    abroad_only: dict[str, list[dict]] = {}
    for code in COUNTRIES:
        if code == "us":
            continue
        apps = charts.get(code, {}).get("top-free", [])
        missing = [a for a in apps if a.get("id") and a["id"] not in us_free_ids]
        if missing:
            abroad_only[code] = missing[:10]

    snapshot = {
        "generated_at": now.isoformat(),
        "countries": COUNTRIES,
        "charts": charts,
        "abroad_only": abroad_only,
    }
    OUT_FILE.write_text(json.dumps(snapshot, indent=None, ensure_ascii=False))
    print(f"wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
