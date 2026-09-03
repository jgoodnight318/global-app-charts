# Global App Charts

Live: https://jgoodnight318.github.io/global-app-charts/

An automatically-refreshing tracker of Apple's official top-free/top-paid
app charts across 12 countries, plus a "Trending Abroad" page (apps big in
another country with no strong US presence — the classic port-it signal).
Fetches Apple's free, public, keyless `rss.marketingtools.apple.com` feed
directly (same data source `~/Projects/horizon_scanner` already validated
as live and stable; this repo calls it independently rather than depending
on that project's internals, so the two stay decoupled).

## Why this play

Research (`~/proposals/RESEARCH_K_LAPTOP_PLAYBOOKS_2026-09-02.md`)
validated "verified-data tool, built fast" (TrustMRR: 48-hour build reacting
to a live discourse moment) as the pattern a 24/7 agent is best suited to —
not because it's parallelizable across niches, but because *freshness* is
the moat and an agent can maintain that tirelessly. "What's #1 in Japan
right now" is inherently more shareable/newsworthy than a static snapshot,
and horizon_scanner's own first run flagged foreign top-chart entries with
no US equivalent as a recurring high-scoring signal — this site makes that
signal itself the product, continuously, instead of a one-off report.

## Mechanism

- `fetch.py` — stdlib `urllib`, no key, hits Apple's charts feed for 12
  countries × 2 chart kinds, writes `charts.json`.
- `build.py` — stdlib, reads `charts.json`, emits the static site into
  `docs/` (home, one page per country, trending-abroad, about,
  sitemap/robots).
- Hosting: GitHub Pages, `main` branch, `/docs`.
- **Self-refreshing**: `launchd` job `com.james.global-app-charts-refresh`
  runs `fetch.py && build.py && git commit && git push` daily at 06:15 (see
  `launchd/com.james.global-app-charts-refresh.plist`) — the site keeps
  itself current with no further action from anyone.
- Monetization: (1) AdSense once approved; (2) an "App Store Optimization
  tools" affiliate placement (Sensor Tower / AppFigures-style affiliate
  programs — free to join) on country pages once there's traffic; (3) a
  future "watch this country" email alert as a Gumroad free-product capture
  (no new account needed).

## 30-day growth plan

1. **Day 0-1 (needs James, 5 min)**: submit sitemap.xml to Search Console +
   Bing Webmaster Tools.
2. **Week 1**: the daily refresh alone gives Google a legitimate reason to
   recrawl often (real content changes daily) — this is the main growth
   lever for this specific site, more than backlinks.
3. **Week 2**: add historical tracking (keep each day's `charts.json` as
   `history/YYYY-MM-DD.json` instead of overwriting) so "X has been #1 in
   Brazil for 9 days straight"-style pages become possible — much stronger
   content than a single-day snapshot.
4. **Week 3**: add Google Play charts once a working scrape path exists
   (horizon_scanner's own notes say Google Play's chart pages are
   currently client-rendered with no server-side fallback — worth
   rechecking periodically).
5. **Week 4**: syndicate the daily "Trending Abroad" list as a short daily
   post via whatever existing posting channel has spare capacity (X/social
   cross-post), since it's genuinely novel content each day.

## Kill criterion

60 days after Search Console submission: if indexed pages stay under 5
**and** referral/organic sessions stay under 10/week, kill it — the content
is inherently low-effort to maintain (one launchd job, no ongoing writing),
so "kill" here means stop actively growing it, not delete it; leaving it
running costs nothing and it may still pay off later as a backlink/citation
source for "what's popular in country X" queries.

## Needs from James

- **Nothing to go live** — already public, already self-refreshing.
- Optional: Search Console + Bing Webmaster sitemap submission; AdSense
  application once there's traffic.
