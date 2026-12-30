# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## What this is

A Python CLI (`mr`) and local web UI that automate CodeMonkey's "Underserved Audience" method: find Steam games with proven demand (many reviews) but poor satisfaction (5–70% positive) in a clear genre tag, estimate their revenue, mine their complaints, and rank them. The method is in `Underserved-Auidience.md` and the requirements (Turkish) in `requirements-summary.txt`; both are local-only and gitignored. Open source (MIT); formerly "Steam Researcher" (`sr`, `SR_*`), renamed because "Steam" is Valve's trademark.

Measurements and experiments behind the decisions below (miner accuracy, LLM trials, backtest and Box Method results) are in `docs/measurements.md`. Update it when you re-measure.

## Commands

```
uv sync                                    # install deps into .venv
uv run pytest -q                           # all tests
uv run pytest tests/test_core.py::test_parse_and_filter   # single test
uv run mr discover --tag "Job Simulator" --min-reviews 100 --rating 5-70 --top 30
uv run mr discover -t Crafting -t Survival  # several tags: only games that have all of them
uv run mr analyze 2336220 --reviews 300     # risks, mining, score for one AppID (--summary: local LLM, needs Ollama)
uv run mr report --tag "Job Simulator" --max-games 15 --reviews 200   # writes reports/job-simulator.md (--summary; --prices: every region's price, ~1 min per game the first time)
uv run mr markets --top 30                  # rank every tag by earlier entrants' hit rate (~4 min first time)
uv run mr runs                              # saved runs
uv run mr ui                                # web UI on http://localhost:8501
uv run market-researcher                    # same as mr; with no command it opens the web UI (what the installers run)
uv run mr --lang tr report --tag "Job Simulator"   # Turkish output (or MR_LANG=tr)
uv run mr cache clear | prune               # prune deletes expired entries and shrinks the file (nothing else ever does)
uv run python -m market_researcher.mining.evaluate [--games]   # miner accuracy against labeled reviews
uv run python -m market_researcher.summary_eval --models gemma3:12b gemma4:12b   # compare summary models (--lang en, --recheck)
uv run python -m market_researcher.backtest --all   # does the unmet share predict later success? (~50 h first time, every tag; --dry-run counts it)
uv run python -m market_researcher.boxcheck         # reviews x45 vs disclosed sales (reports/box-check.md)
uv run python -m market_researcher.game_backtest    # does the score (or anything known about a game) predict hits in its niche? (reports/game-backtest.md; --dry-run counts it)
MR_LIVE=1 uv run pytest tests/test_live.py -v       # do Steam/SteamSpy still answer as we parse? (~20 s; CI weekly)
uv run --with playwright pytest tests/test_ui.py    # browser smoke test, if .venv lacks Playwright
```

Tag names are Steam tag names (e.g. "Job Simulator", "Colony Sim"; SteamSpy's older names in `config.STEAMSPY_TAG_NAMES` also work); matching is case-insensitive. Up to `config.MAX_TAGS` (5) tags per search.

## Architecture

The pipeline is `sources/*` (fetch) → `models.Game` (normalize) → `discover.filter_candidates` → `boxmethod.estimate` → output. `pipeline.py` holds the steps the CLI commands and the web share: `verify_games` enforces "Games Only" (Steam appdetails per result, since SteamSpy has no type field; ~1.5 s per game the first time), and `analyze_game` builds an `Analysis` (game, details, flags, mining, `Opportunity`). Put new per-game logic in `analyze_game`, not in the CLI or the server. **SteamSpy lags new games:** until it indexes one it sends name/price `null`, positive/negative 0, tags `[]` and owners "0 .. 20,000" (SHRED A BILLION, Lost Bitcoin, Unharvest, Dec 2026: paid games showed as F2P with no revenue). So `analyze_game` takes the price from Steam's appdetails (`store_price`), tags from Steam when SteamSpy has none (`with_store_tags`, `steam_store.store_tags`: `IStoreBrowseService/GetItems`, names via the tag catalog; tests fake it in `conftest.no_store_tags`), builds the game from appdetails when SteamSpy doesn't know it, drops SteamSpy's owners and `steamspy_rating` for an unindexed game, and raises `notices.NoReviewNumbers` instead of ranking a game with 0 reviews when Steam sends no review numbers either.

**Tag searches:** `pipeline.tag_games` lists the games with all tags and a review score (10+ reviews) from Steam's store search, in one query (`steam_search.games_by_tags`); Steam does the intersection. Its review numbers are English only (filters and market stats use them; analyzed games get all languages). For most games that's the same count; re-checking games near the cutoffs was measured and not adopted (`docs/measurements.md`). Not SteamSpy: its tag lists missed most games (Colony Sim: 34 of 472 with 100+ reviews, Nov 2026; `docs/measurements.md`). A tag missing from Steam's catalog raises `pipeline.UnknownTag`. Titles, notices and report file names use one label, `pipeline.tag_label` ("Crafting + Survival").

**Parallel analysis:** `run_tag` analyzes games in a thread pool (`config.ANALYZE_WORKERS`); each starts as soon as it passes the store-type check. `run_tag` records per-game failures in `TagResult.failed` and keeps going. A failed review fetch sets `review_error` instead of dropping the game; a failed positive-review fetch keeps the negative sample.

### Scoring (`scoring.py`, `peers.py`)

Since Nov 23 2026 (#12): 100 x the hit rate of the game's similar games / `config.PEER_RATE_FULL` (25%, capped), minus fixed penalties per risk flag (`RISK_PENALTIES`). Similar games ("peers") share 2 of its first 3 store tags; counted are those the store dates 48-24 months ago, a hit has 500+ reviews at 80%+ positive today (`peers.build`, like `pipeline.earlier_hits`). Chosen by the game-level backtest with a rule fixed before the run (below); demand x dissatisfaction, the formula before, predicted nothing beyond its demand part.
- Needs every rated game on the store (`pipeline.read_peers`, the Markets read: ~4 min the first time, cached a week). A tag search's own games weren't enough (+0.62 vs +0.94). The web reads it once in the background into a shared index (`server._peer_index`, rebuilt after `TTL_PEERS`); a finished run is scored when it's next asked for (`_score_run`) and saved; the page polls until then (`waitScores`, `#peers-line`; a game opened by AppID: `waitGameScore`, `GET /api/peers`). The CLI reads it itself. Tests never read it (`conftest.no_peer_read`).
- `Opportunity.score` is None until then (`peers` None), or with fewer than `MIN_PEERS` (10) similar games, or for games the store search doesn't list. Ranked last; ties (a niche shares a score) by review count (`report.rank`). Runs saved before #12 load with score None (`Opportunity._old_formula`) and are rescored on view.
- Demand, dissatisfaction and fixability are computed and shown (score card, map axes), not counted. Review bombs: `risk.rating_without_bombs` still sets `effective_rating` for display. Flags in `EXCLUDE_FLAGS` (`not_game`) drop a game from the ranking.
- Color steps are 67/42 (`palette.scoreLevel`, hit rates ~17%/10.5%; the map adds 30), `notices.WEAK_SCORE` is 25 (6.25%). Move them whenever the formula changes.
- `config.SCORE_VERSION` (5) is in `runs.compare_key`: bump it when the formula changes, so old runs aren't compared with new ones.
- The words beside the score (`scoring.verdict`: "Similar games often/sometimes/rarely became hits") describe the evidence; `scoring.why` adds the similar games, demand and rating in sentences. `scoring.explain(analysis)` fills the score card (each part, counted or not, its basis, each penalty, `pending`). Change wording there, not in JS.
- The name `niche` is taken by a risk flag (VR, NSFW...): the score's concept is `peers` in code, "similar games" in the UI.

### Risk checks (`risk.py`)

Each check returns `RiskFlag`s; thresholds live in `config.py`. `risk.checks` lists every check, passed or flagged, for the History tab.
- Spike detection skips the launch window. A spike at least 60% negative is a review bomb, and so is a surge of negative reviews alone (`find_negative_spikes`: 50+, 10x the median period's, a negative share 2x that of all other periods; it caught Big Walk's Nov 2026 bomb, which the volume spike missed); otherwise a "Review spike" (code `streamer_spike`; the old flag message stays in `i18n_tr` for saved runs). It reports the rating with spikes excluded.
- `recent_activity` counts reviews in the last 12 months ("Last 12 mo"); a game 2+ years old with under 5% of its reviews there gets `fading_demand`. `recent_rating` is the % positive of those months. Both count back from `Analysis.analyzed_at`, so a saved run shows its own day's figures.
- `check_recovered` flags `recovered` (-20) with 50+ recent reviews rated 15+ points above all time, or 70%+ for a game under 70% all time (a game always liked hasn't recovered; this mattered once liked games could score). Not lower than 50: with 30 the noise was too large (Bus-Simulator 2012, no updates since 2013, was flagged).

### Review mining (`mining/`)

Keyword-only. LLMs and embedding classifiers were measured and not adopted (`docs/measurements.md`); `mining/llm.py` only holds the Ollama calls the summaries use.
- `mining.mine(negative, positive)` returns a `MiningResult`. Categories, their regex patterns and design pillars are data in `mining/lexicon.py`: tune that file, not the code.
- A category counts at most once per review; `share` = that count / negative reviews. Reviews under `SHORT_PLAYTIME_MINUTES` (2 h) count half in `share` and `fixability` (not skipped: most are real crash-on-launch reports); `count` stays raw.
- Negation ("no bugs", "never crashed", "hardly/barely/scarcely any/ever"; up to 2 words between, more only before "a single/any/even one": "never had a single bug", `NEGATION_ANY`, since a plain 3-word gap hid complaints like "never seen so many bugs") applies only to categories with `negatable=True` ("not enough content" is still a complaint). Bare "barely"/"seldom" are not negations ("barely playable"). **Gotcha:** negation also discards "no optimization"; such phrases need their own pattern starting at the negation word (`(?:no|not) optimi[sz]\w*`).
- A vehicle crash is not a bug: "crashed into", "crashed my/the car", "crash site/landed" (`lexicon.CRASH`), and a vehicle up to 2 words before ("my plane crashed", `lexicon.CRASH_SUBJECT`, checked in `keywords._hits`). "The game crashed" after a vehicle still counts.
- An abandoned place in the game isn't an abandoned game: "abandoned" followed by a place ("seemingly abandoned, ruin", "abandoned school setting") doesn't count (`lexicon.PLACES`, `ABANDONED`). "Abandoned ship" still does.
- A fix reported as done is not a complaint either: "they fixed a lot of the bugs" (`lexicon.FIX_DONE`, checked in `keywords._fixed` for negatable categories). "fixing", conditions and denials before the doer (`FIX_UNLESS`: "if/when/until/by the time/hope/never...") still count. A negated fix isn't a negation of the complaint: "devs never fixed bugs", "no fixes to bugs" still count (`lexicon.NEGATED_FIX`, `keywords._negated`).
- Quotes come from the most helpful reviews (`votes_up`), windowed around the match.
- "What players love" (formerly core fantasy) is 2–3-word phrases counted per review across positive reviews; generic words are filtered by `STOPWORDS`/`GENERIC` in `mining/keywords.py`.
- `idea_praise_share`: negative reviews that still praise the idea, its potential or the game as a whole ("great idea, bad execution").
- `fixability`: share of complaint mentions in fixable categories. `scope_unrealistic` and `price` are not fixable; `content` and `abandoned` are (the user's decision).
- `price` ("Not worth the price / pay-to-win") and `cheaters` exist since Nov 2026. "cash grab" stays in `abandoned`.
- Sample: `pipeline.review_sample` mines half the most helpful reviews and half the newest, deduped. `recent_share`/`trend` need `RECENT_MIN_NEGATIVE` sampled negative reviews from the last 12 months.
- **Adding a pattern:** keep it only if 80%+ of its hits across all fixture files are real complaints of that kind (read them). Tune on `labeled_reviews.jsonl` and the Claude set; never on `labeled_reviews_holdout*.jsonl`. Re-run `mining.evaluate` after every lexicon change; `tests/test_miner_accuracy.py` keeps floors just under the current scores.
- **Label sets** (`tests/fixtures/`): `LABELING.md` (Turkish) is the guide for every set; the user's answers in blind checks set its rules. `claude_labeled_reviews.jsonl` is for tuning only, never for measuring; `tests/test_label_fixtures.py` keeps it apart from the human sets. Only schema 2 rows (`"schema": 2`) label `price` and `cheaters`; `evaluate` scores those categories only there. Rows marked `unsure` are skipped. New samples: `scripts/sample_reviews.py <appid>...`; labeling: `scripts/label_server.py <input.jsonl> --out <answers.jsonl> [--sample N] [--exclude done.jsonl]` (blind); agreement: `scripts/label_agreement.py <first> <reference>`.

### Market view and track record

- `market.py` (pure): `market_stats(games, ...)` describes a tag from the search's game list: games, games with demand, underserved, well served (`config.WELL_SERVED_RATING`, 85%+) and the unmet share (underserved / (underserved + well served)). Stored in `TagResult.market`. Also the price range of paid games with demand (median and middle half of undiscounted list prices, and the well-served median; each needs `MIN_PRICED` = 3 games, else None), appended by `market.summary()` (`price_text`), never written by the model.
- `pipeline.run_markets` computes it for every Steam tag from one read of every rated game (`steam_search.games_by_tags(http, [])`, which calls `rated_games`, ~4 min first time, cached a week; `mr markets`, the web's Markets view). A row carries only a game's first 7 tags (`Game.tag_ids`), so a tag's market has 41-65% of the games its search finds (the user chose this over ~9 h of per-tag reads; the page says so). `MarketsResult.skipped`/`failed` only exist in old saved runs. Ranked by `market_rank`: the earlier entrants' hit rate, estimated without histograms by `pipeline.earlier_hits` (games the store dates 48-24 months ago, and those now at 500+ reviews and 80%+; Spearman +0.86 with the exact track record across 363 tags), stored as `TagMarket.entrants`/`hits`, sorted by the low end of its 95% Wilson interval (`market.wilson_low`, so tags with a few lucky games don't lead; it predicted as well in the backtest); tags under `MIN_TRACK_ENTRANTS` last. Not by the unmet share, well-served games or market size, which the backtest found predict nothing.
- **Track record:** `pipeline.track_record` counts, with `backtest.outcomes`, the games released 48–24 months ago and the hits among them (500+ reviews at 80%+ in their first 24 months), from one review histogram per game with 10+ reviews (cached 30 days, `backtest.HIST_TTL`), skipping games the store dates over `config.TRACK_RELEASE_MARGIN` (3) months before the window (`Game.release_date`, search rows only). Over `config.TRACK_MAX_GAMES` (800) such games: `too_broad`; under `market.MIN_TRACK_ENTRANTS` (10): "too few to tell". The web measures it after showing a run (`POST /api/tag-runs/{id}/track`, in the background, job pinned, saved as `TagResult.track`); a running search cancels it (they share Steam's store host). `mr report` doesn't measure it (up to ~20 min).

### LLM summaries (`summary.py`)

Ollama at `config.LLM_URL`, model `config.LLM_MODEL` (gemma4:12b, chosen for both languages by `summary_eval.py`). HTTP to Ollama goes through `mining/llm.post_chat`, not `HttpClient` (local, uncached, unthrottled). Ollama missing: `notices.llm_unavailable`. `llm.think_setting` turns thinking off for every model that has it (gpt-oss only down to "low"): with it on, summaries took ~3x longer.
- **Opportunity summary:** reads the top `SUMMARY_GAMES` ranked games (`evidence()`, always English) and writes `pitch`, `loved`, `complaints`, `build`, `caveats` in the interface language. Each point names its games; `parse()` drops names not in the evidence and points left with none (except caveats). Written only on request, saved in `TagResult.summaries[lang]` via `RunStore.update_result` (keeps the run's time).
- **Game summary** (`write_game`): `game_evidence()` is `_game()` plus up to `GAME_SUMMARY_REVIEWS` negative reviews no category matched (`uncovered()`); writes `why`, `fix`, `other`. An `other` point whose quote isn't in those reviews is dropped. Saved in `TagResult.game_summaries[appid][lang]`; reviews are re-fetched with `pipeline.review_sample` (answered by the cache). A game opened by AppID gets one too (`POST /api/games/{appid}/summary`), saved in the runs DB's `game_summaries` table (`RunStore.game_summary`/`save_game_summary`), so it outlives the in-memory analysis.

### Saved runs and shortlist (`runs.py`)

- Every finished web job and `mr report` run is saved to `config.RUNS_DB` (`~/.local/share/market-researcher/runs.sqlite`, apart from the cache so `mr cache clear` keeps it), as JSON via pydantic `TypeAdapter`. A tag run is compared with the last earlier run with the same tags (any order), filters and reviews per game: `score_change`/`new`, shown as ▲/▼/new.
- Shortlist: the `shortlist` table in the same DB (`RunStore.star`/`unstar`/`set_note`/`shortlist`). `PUT /api/shortlist/{appid}` with `run_id` stars a game with a snapshot from that run (`server._snapshot`; a card shows rating, reviews, top complaint and est. revenue; its revenue is `net_revenue`; snapshots without it, some with a gross `revenue` from before #48, get it once, saved: from their saved run, else their reviews x Steam's appdetails price, `_add_revenue`); starring again refreshes the snapshot but keeps the note and time. With `note` it sets the note; with neither it stars a game analyzed by AppID (`server._single`, latest `SINGLE_KEEP` analyses). Also `GET`, `DELETE`, `GET /api/shortlist.csv`. `GET /api/shortlist/compare?appid=..` returns `game_json` of each starred game as in the run it was starred from (`_starred_analysis`; a deleted run's game is analyzed again); the Shortlist view's "Compare" checkboxes (2 to `COMPARE_MAX` 4) show them side by side in `<dialog id="compare">`.

### Web server (`web/server.py`)

FastAPI, display-only, bound to 127.0.0.1 by `mr ui` (uvicorn). The frontend never re-implements math: `game_json()` adds `box`, `store_url`, `rating`, `score_explained`, `verdict`, `why`, `checks` etc.
- One shared `HttpClient` (`server._http()`) for all jobs and lookups: each client has its own per-host rate limit, so separate clients would hit Steam twice as fast. Tests point `server._http_client` at a temp cache.
- Jobs: `POST /api/tag-runs` starts `pipeline.run_tag` in a background thread (in the language of the request, via `contextvars.copy_context`); `GET /api/tag-runs/{id}` is polled. The in-memory dict keeps running jobs plus the `JOBS_KEEP` (10) most recently used finished ones; `_job()` reloads older ones from saved runs. A job whose summary or track record is being written is pinned (`_pinned_job`) so two copies never save over each other. `GET /api/games/{appid}` runs `analyze_game` synchronously.
- Status: `step`, `eta` (`server.eta()` extrapolates the current step's pace; None until one item is done and 3 s have passed), `games` (each game's stage from `run_tag(..., on_game)`: `store`, `details`, `reviews` with pages read, `done`), and `slow` (`notices.slow_reviews`, once per job, when a game waits `SLOW_REVIEW_SECONDS` for a review page).
- Cancel: `POST /api/{tag,market}-runs/{id}/cancel` marks the job cancelled at once; its `on_step` raises `pipeline.Cancelled` at the next step (`run_tag` calls it at least every second and drops games not started yet). Cancelled runs aren't saved; fetched data stays cached.
- Regional prices: `GET /api/games/{appid}/prices` runs `pipeline.regional_prices` synchronously (one Steam appdetails request per `config.PRICE_COUNTRIES` country, ~1 min uncached, cached `TTL_STORE_DETAILS`), then `regional.compare` (pure: undiscounted price in USD, `vs_us`, cheapest first, not-sold last). Without exchange rates the local prices still come back with `notices.no_exchange_rates`.
- Cache endpoints: `GET /api/cache` (`Cache.stats()`, `warn` over `config.CACHE_WARN_BYTES`), `POST /api/cache/prune`, `POST /api/cache/clear`. Both answer 409 (`notices.cache_busy`) while any job runs, since VACUUM holds the shared cache's lock. Nothing is deleted automatically.
- Tag list: `GET /api/tags` → `steam_store.tag_names` (Steam's `IStoreService/GetTagList`, ~450 tags, cached 7 days). An unknown tag is one missing from Steam's catalog (`steam_store.tag_ids`); `notices.unknown_tag` suggests close matches.
- **Page caching:** `server.versioned_index()` serves `index.html` with `?v=<hash of the static files>` on `app.js`, `style.css` and, through the import map, every local module; `/` and `/static/*` also get `Cache-Control: no-cache`. Without this a browser kept an old cached `app.js` next to a newer `index.html` and the search hung on "Searching...". Keep local script imports as absolute `/static/<file>.js` paths so the import map can version them.

### Frontend (`web/static/`)

Plain ES modules, no build step, nothing loaded from outside the machine. `app.js` handles data, the views and the drawer; `map2d.js` draws the SVG map; `palette.js` reads colors for JS; `i18n.js` holds the page's Turkish catalog.
- **Layout** (the user's "1b" design, no sidebar): a glass top bar (#31: 85% of `--bg` with a backdrop blur, solid without `backdrop-filter` or with `prefers-reduced-transparency`; in Chromium (`.lg-refract`, set in `app.js`) the SVG filter `#bar-glass` in `index.html` also bends what passes under its bottom 10px, #38; on desktop it lies over the main area, which scrolls under it, with `--topbar-h` kept by a `ResizeObserver` in `app.js`; the drawer starts below it) (brand link to `/`, Games | Markets | Shortlist nav, the search box `#tag-form`, help `#help-toggle`, terms `#terms-toggle` (icons under 1600px, and no brand name under 1280px, so the bar stays one row on desktop, #36), cache button `#settings-toggle`, separate language `#lang` and theme `#theme` switches; the user wants them apart, not in a menu); Search, How it works and Choose tags carry `.liquid` (#42: a lit rim, a sheen and a glow in CSS, off with `prefers-reduced-transparency`), the main area with the current view, and the details drawer (`#drawer` / `#panel`) as a second grid column while a game is open. At 1000px or less the drawer is a full-screen sheet. **Wide view** (`body.drawer-wide`, `applyWide`): the drawer covers the main area with a centered ~920px column (4 stats in a row, complaints and what players love side by side). A game not in the ranking (opened by AppID) always opens wide; a ranking game opens beside the ranking and `#drawer-expand` toggles `state.wide`, which closing the drawer resets. Another view or a new search leaves it. Over 1000px only. A finished search opens its top game only on screens over 1000px.
- **Search box:** a checklist dropdown of tags (typing only filters; ticked tags show as chips; falls back to comma-separated text if `/api/tags` fails). An AppID or store link in it (`parseAppid`) offers "Open game N". With nothing typed it lists past searches (`loadRuns`, from `RunStore.searches`: one row per search, i.e. the newest run per `compare_key` and one for all market rankings, with how many times it ran; searches that found no games go last; rows sharing tags show their filters). Nothing is deleted by this. Filters and tags are remembered in localStorage (`filters`); nothing is pre-picked on a first visit; `PRESETS` only fill the fields.
- **Home** (#27): with no result and no search running (`updateHome`), `#games-view.is-home` is a bento grid: the title area becomes the hero (Choose tags, filters) over a slow WebGL gradient (`hero.js`, written from scratch after ruucm/shadergradient; colors `--hero-1..4`, never brighter than `--hero-4` so the hero's text keeps its contrast; a still frame with `prefers-reduced-motion`, the CSS gradient without WebGL; it runs only while shown; elements marked `data-glass` in the hero, the filter chip and Choose tags (#42, tinted violet), are liquid glass the shader refracts and rim-lights, #37, after dashersw/liquid-glass-js, whose html2canvas snapshot can't capture a WebGL canvas; they stay solid without WebGL), beside Recent searches, Top markets (the latest saved market ranking) and Shortlist cards (`loadHome`, `renderHomeShortlist`). The ranking table is hidden there. The hero's right side shows the logo mark as slow liquid metal (`liquid-logo.js`, `#hero-logo`, #30: shader adapted from collidingScopes/liquid-logo, MIT, license in `static/liquid-logo.LICENSE.txt`; violet and `--logo-*` tokens, recolored by `setTheme`; the plain SVG mark without WebGL, a still frame with `prefers-reduced-motion`, hidden at 1000px or less; it runs and stops with the gradient).
- **Games view:** title, market sentence (`renderMarketLine`, descriptive, never a forecast), track line (`#track-line`), narrowing chips (`#narrow-line`: the other tags 2+ ranked games share, `market.related_tags` in `tag_result_json`; a click adds one to the search's tags in the box like a panel chip), filters button (`#filters-toggle`, popover inputs belong to `#tag-form` via `form=`), AI chip (`#ai-chip`). The ranking has 5 columns (#, game with a ⚠ −N risk badge from `score_explained.penalties`, score pill, biggest complaint, revenue); the first `SHOWN` (8) rows show. List | Map is remembered as `gamesMode`; the hidden map has zero size, so bubbles are drawn only while it's shown. While a search runs, `#search-status` shows "Step N of 3" and `#live` lists each game (`renderLive`).
- **Drawer tabs:** Overview, Complaints, Summary, History (`TABS` in `app.js` names their indexes). Tag chips (`pickTag`) add or remove their tag in the search box, which the first click in another game's panel clears; Search runs it. Markets rows do the same (the cards above them still search at once). The panel's ‹ › buttons and J/K (`stepGame`) go to the next or previous game of the ranking on the same tab.
- **Map** (`map2d.js`): x = demand, y = dissatisfaction, size = revenue, color = score; hover card `mapCard` in `app.js`; `axes` from `tag_result_json` so ticks read in reviews and % positive; F2P games get the smallest bubble and stay out of the size scale.
- **Colors** come from `style.css :root` only (dark), with `:root[data-theme="light"]` overriding the same tokens. Every violet role (accent, score, map, AI boxes, hero) in both themes is a step of one scale, `--violet-900..50` (the "Lavender" palette, #28); the logo keeps its own `--logo-bg`. Light text goes on 700 and darker, dark text on 300 and lighter. Use `--accent-ink` (not `--accent`) for violet text and `--shadow` for shadows. An inline script in `index.html` sets `data-theme` before the first paint; `setTheme` redraws the map, panel and History chart, which hold colors outside CSS.
- **Fonts:** Inter (text and numbers, tabular figures set on `body`) and Space Grotesk (headings and big figures, `--font-display`) are bundled in `fonts/` (variable woff2, latin + latin-ext for the Turkish letters, Fontsource 5.3.0, SIL OFL with the licenses beside them), declared at the top of `style.css`. No monospace font since #40 (a serif for headings was tried there and rejected: it clashed with the logo).
- **Logo:** sources in `logo/`. The top bar inlines `mark-small.svg` with the `--logo-bg`/`--logo-fg` tokens; `web/static/` holds copies of `favicon.ico`, `mark.svg` (as `favicon.svg`) and `mark-192.png`. Copy them again if the logo changes.
- **Terms and help:** project words get an ⓘ (`info(key)`; static ones are `<button class="info" data-term>` beside a `<span data-i18n>`). All texts live in `terms()` and `riskTerms()` in `app.js`: change wording there. One delegated, capturing click listener toggles `#term-tip`. The help `<dialog id="help">` ("How it works") is a short, static `data-i18n` guide to using the app (the user wants it short: no method details or measurements there); the Terms button opens `<dialog id="glossary">`, filled by `renderGlossary` from `terms()` and `riskTerms()`.
- **Address bar:** `#/run/<id>[/<appid>]`, `#/game/<appid>`, `#/markets`, `#/shortlist` (`routeOf`), so Back/Forward, reload and bookmarks work. The run's id, never its tags: a reload must not search again. `syncRoute()` pushes a history entry when the route changed (called from `selectGame`, `closeDrawer`, `setTableView`, `analyzeGame`, `showResult`); `route.hold` keeps a multi-step change (a result opening its top game, `applyRoute` on popstate and at start) to one entry. A run opened from the address (`applyRoute`) shows its notices above the ranking but doesn't toast them again.
- **Tab title:** `statusBox` puts a running search's or market build's progress in `document.title` (`renderTabTitle`); one that finishes while the tab is hidden leaves "✓ <label>" until the tab is seen again.
- **Notices:** toasts (`toast`/`notify`), and a search's warnings also stay in `#result-notices`. A notice's `action` adds a button there: "Not every candidate analyzed" has `analyze_more` (below `notices.MAX_ANALYZE`), which reruns the search with 15 more games (`analyzeMoreButton`; the games read before come from the cache). The shortlist state (`state.shortlist`) redraws every `.star[data-appid]` via `refreshStars`.
- **Regional prices:** the Overview tab's "Regional prices" section (`pricesSection`/`loadPrices`) loads only on a click and keeps the answer per appid for the page's lifetime; country names come from `Intl.DisplayNames`. The rates credit link under the table is required by open.er-api.com's terms.
- **Keyboard:** anything that opens on click goes through `clickable(node, fn)` (Tab stop, Enter/Space); sort headers get `aria-sort` via `markSorted`. `openDrawer(focus)` moves focus to × (or "← Ranking"), `closeDrawer` returns it; the search's own pick of the top game passes `focus = false`. Panel tabs are ARIA tabs. `prefers-reduced-motion` turns off animation and smooth scrolling.
- **Safety:** put review text into the DOM only via `textContent` (the `el()` helper), never `innerHTML`.
- **README screenshot:** `docs/screenshot.png` (a real Colony Sim search, dark theme, 1440x900 at 2x, Playwright). Retake it when the layout changes, and check the quote in the drawer makes sense.

### Interface language (English or Turkish)

Review mining and Steam data stay English.
- **Python:** write `_("Only {n} game(s) passed.", n=n)` (`i18n.py`) and add the Turkish to `i18n_tr.TR` with the same `{placeholders}`. The language is a `ContextVar`: `use("tr")` for a block, `mr --lang tr` / `MR_LANG` for the CLI, the `X-Lang` header or `?lang=` per web request.
- **Numbers:** the same format specs come out Turkish (`{n:,}` → 1.460, `{x:.0%}` → %73, `{x:.1f}` → 0,5). Where English writes `{x:.0f}%`, Turkish writes `%{x:.0f}`. For bare numbers use `num()` / `fmt()`.
- **Stored text:** `N_("...")` marks text translated where it's shown (`RISK_LABELS`, `FIELD_LABELS`). Risk flags store `template` and `params` (`flag.text()`); old runs only have English `message`. Complaint labels, pillars and trends stay English in the data and are translated on output (`trend_kind`).
- **Report:** `report.md.j2` uses `{{ _("...") }}`; the English output must stay as it was. The CSV stays English.
- **Web page:** `i18n.js` has one `"English": "Türkçe",` entry per line; `t("...")` must be called with a literal. Static text in `index.html` is marked `data-i18n`, attributes `data-i18n-attr="title,..."`.
- `tests/test_i18n.py` fails if any `_()`/`N_()`/`t()` literal or `data-i18n` text lacks a translation with the same placeholders. The user is a native Turkish speaker and reviews the wording.

### Messages, CLI and reports

- User-facing messages come from `notices.py` as `Notice(level, title, message, hint)`, shared by the CLI (colored) and the web (toasts). Add new cases there, not ad hoc in the UI; only instant field validation lives in JS. `friendly_error(exc)` turns exceptions into plain language. CLI commands are wrapped in `_guarded` (no traceback unless `MR_DEBUG=1`).
- `mr report --prices` adds each ranked game's regional price table (`cli._regional_prices`, `pipeline.regional_prices`; a game that fails is left out with a warning). Country names come from `regional.COUNTRY_NAMES` (translated in `i18n_tr`), since Python has no `Intl.DisplayNames`. The local price shown is the undiscounted one (Steam's `initial_formatted`), like the dollar column.
- `report.py` renders `templates/report.md.j2` with Jinja2. Arbitrary text going into the template must pass through the `md` filter (escapes pipes, flattens newlines).

### HTTP and cache

- **All network access goes through `http.HttpClient.get_json`:** per-host throttling (`HOST_INTERVAL`, `URL_INTERVAL`), tenacity retries on 429/5xx (other 4xx fail fast; empty responses aren't cached), and the SQLite cache. One request in flight per host; different hosts run in parallel; `HttpClient` and `Cache` are thread-safe. Redirects raise instead of being followed, because Steam signals an unavailable endpoint by redirecting to its homepage. Steam's review API can be very slow, so it has a shorter timeout (`HOST_TIMEOUT`).
- `cache.Cache`: `~/.cache/market-researcher/market_researcher.sqlite`, table `responses`, zlib-compressed JSON, WAL mode, TTLs in `config.py`. An older plain table `cache` in the same file is never read (an older installed copy sharing the file would fail on compressed rows) and is dropped by prune/clear. Expired rows stay until prune or clear; both VACUUM.
- New data sources go in `sources/` as modules that take an `HttpClient`. Keep parsing separate from fetching (e.g. `steam_search.parse_search_page` is pure, so tests feed it inline HTML).
- `notices.first_run_seconds_per_game` estimates a run's time from the review requests per game (~20 s at 200 reviews) and warns over `SLOW_RUN_SECONDS`.
- Tunable thresholds live in `config.py`: filters, Box Method multipliers (30/45/100), TTLs, User-Agent. Steam appdetails is cached 1 day (`TTL_STORE_DETAILS`, so `deep_discount` sees current sales); SteamSpy details 7 days.

### Game data

- `Game.rating` is % positive (0–100). `Game.base_price` is the undiscounted US price.
- **Revenue price** (#45): the Box Method multiplies copies by `Game.box_price`. For analyzed games `pipeline.with_language_prices` counts reviews in `config.LANGUAGE_COUNTRIES` (Turkish, Simplified and Traditional Chinese, Russian, Brazilian Portuguese, Korean, Japanese; one review request each, +10 s per game the first time; the last three since #50, measured in `docs/measurements.md`) and prices those with `MIN_LANGUAGE_SHARE` (2%)+ at that country's undiscounted price (`Game.language_prices`); the rest count at the US price. Falls back to `base_price` for free games, runs saved before it, a failed request, or a review total that isn't Steam's own. Search lists and tag markets still use the US price. `report.price_basis` says which prices were used (CLI, report, drawer). `boxmethod.estimate(game)` gives the one revenue figure shown everywhere (#48; the user found gross beside net confusing): what is left after VAT (`LANGUAGE_VAT` per priced language, `OTHER_TAX_SHARE` for the rest), `REFUND_SHARE` and `STEAM_CUTS`. It leaves discounts out on purpose (the user's choice: no public price history, so any figure is a guess), and the publisher's share, withholding and income tax; the UI says so. VAT rates come from Steam's tax FAQ table: re-read it now and then. The `language_prices` and `LANGUAGE_VAT` keys must match `LANGUAGE_COUNTRIES`.
- **Official review numbers:** search results use the store search's English-only counts; analyzed games get Steam's own via `pipeline.official_reviews` from `steam_store.review_summary` (GetAppReviews' `query_summary` with `languages: ["all"]`, which matches the store page's "All Reviews" and excludes confirmed review-bomb periods; without `languages` it is English-only). Fallback: histogram totals, then SteamSpy. The histogram also wins when the summary is under half its total (GetAppReviews can be wildly low). `Game.rating_source` and `steamspy_rating` record the choice (`report.rating_source_text`); SteamSpy can be far off.
- A second call with `filter_offtopic_activity: 0` counts review-bomb periods too; the difference is `Game.offtopic_reviews`, which `Game.reviews` (demand, Box Method) includes but `Game.rating` doesn't.

### Tests

- `tests/conftest.py` points `config.CACHE_DB` and `config.RUNS_DB` at temp files for every test (`Cache()` and `RunStore()` read them at call time), so no test touches the user's data, which a long backtest may be using.
- `tests/test_web.py` uses FastAPI's `TestClient` with `pipeline.run_tag`/`analyze_game` monkeypatched (no network); an autouse fixture points `server._runs` at a temp DB. `tests/test_ui.py` drives the real app with Playwright (pipeline faked) and skips without Playwright or a browser; `test_ui_keyboard`, `test_ui_logo_goes_home` etc. live there. Check JS syntax with `node --check`.
- `tests/test_live.py` checks every outside endpoint once against Stardew Valley and Colony Sim/Incremental; skipped unless `MR_LIVE=1`, uses a throwaway cache. `.github/workflows/live.yml` runs it Mondays 06:00 UTC, so a failure emails the owner. GitHub turns off scheduled workflows after 60 days without commits; re-enable it in the Actions tab.
- CI (`.github/workflows/test.yml`) runs everything on every push, and builds the wheel and runs both commands from it (catches files missing from the package).

## Backtest (`backtest.py`)

Checks the market claim: did tags with a high unmet share at a past date T later reward new games?
- Each game's review histogram gives its reviews and % positive at any month and its release month (first month with a review; Steam reviews start Oct 2010). `game_at` rebuilds the game as it was at T, so `market.market_stats` runs unchanged. Entrants are released in the 24 months after T. Hit: >= 500 reviews at >= 80% in the first 24 months; sold: >= 500 reviews. Cutoffs 2019-01 to 2022-01; `RECENT_CUTOFFS` 2023-01 and 2024-01 with 12-month windows.
- Success rates fall year by year, so every statistic is computed within each T, then averaged (`per_cutoff`).
- `verdict` writes "holds" only if all four pass: rho > 0, its interval above 0 (resampling tags), rho > 0 with market size held fixed, top fifth's hit rate >= 1.25x the bottom's. Fixed before the results were seen; don't loosen them. `candidate()` holds the adoption rule for other measures (`CANDIDATES`).
- **Data:** the same read of every rated game as Markets (first 7 tags per game), not SteamSpy. Results before Nov 2026 used SteamSpy lists.
- **Tuning on it:** use only the 2019-01 and 2020-01 cutoffs; adopt a change only if it also wins on 2021-01 and 2022-01. Never tune on the recent cutoffs.
- Histograms are cached 30 days (`HIST_TTL`); `--all --dry-run` counts the fetches. Biases (survivorship, today's tags, review bombs in the histogram, games with < 10 reviews left out) are listed in the report.
- **Result (Nov 2026, 357 tags, 72k games):** the unmet share does not predict hits (it predicts sales somewhat). Only the earlier entrants' hit rate does (rho +0.47, recent +0.51): the app uses it (Markets ranking, track record). Well-served games and market size, adopted on SteamSpy's incomplete lists, failed the adoption rule on complete data. So the app presents the unmet share as a filter for exploring, never a forecast; the `unmet_share` ⓘ (also in the Terms dialog) says so.

## Game-level backtest (`game_backtest.py`)

Tests what `backtest.py` doesn't: the per-game score. For each game X with 100+ reviews at T, X's niche is the games sharing 2+ of X's first 3 tags (`NicheIndex`: pair and triple counts, inclusion-exclusion); the outcome is the hit rate of the niche's entrants after T. Measures in `MEASURES` (the score without penalties, dissatisfaction, % positive, demand, demand x satisfaction, the niche's earlier entrants' hit rate), judged by `backtest.candidate()` unchanged; `GameRow` has the field names it reads. Fixed on Nov 23 2026 before any result was seen: don't change the design or the rule after looking. Histograms only for games with 100+ reviews today; smaller entrants are dated by the store date.
- **Result (Nov 23 2026, 35,875 rows):** satisfaction and dissatisfaction predict nothing (rho about 0 both ways). The demand x dissatisfaction score passed (+0.32) only through demand (alone +0.33); the floor-less one failed. The niche's earlier entrants' hit rate is far stronger (+0.75). Score candidates added afterwards with a rule written first (module docstring): demand x niche rate +0.65, Wilson +0.72, so the plain rate became the score (#12). Numbers in `docs/measurements.md`.

## Box Method check (`boxcheck.py`)

`tests/fixtures/sales_disclosures.jsonl` holds developer- or publisher-reported unit sales with sources and the date each refers to (`as_of`). Add rows as disclosures turn up: units, not revenue; the date known to the month; `steam_only: false` when other stores are counted. The rules for changing the multiplier (B/C/D/E, split by `(appid // 10) % 2`, adopted only with 10%+ lower median error both ways and no fewer within 2x; the small-games rule E needs 8+ new small games) are fixed in `boxcheck.py`. None has been adopted: x45 stays. Gross is units x undiscounted price, not income. The check compares units, so regional prices don't affect it.

## Installing and releasing

- `install.ps1` (Windows) and `install.sh` (macOS/Linux) install uv if missing, then `uv tool install --force --refresh --python 3.13 <source>` (default: the main branch's GitHub zip, so no git is needed; the repo must be public); `install.ps1` adds a desktop shortcut to `market-researcher.exe`. Test them without touching the real system: `UV_TOOL_DIR`/`UV_TOOL_BIN_DIR` at a temp folder (the scripts then skip `uv tool update-shell`), `MR_SOURCE=<built wheel>`, `MR_NO_SHORTCUT=1`.
- `market-researcher` (`cli.start`) is `mr` that opens the web UI when no command is given (also with only global options such as `--lang tr`).
- `.github/workflows/release.yml`: pushing a `v*` tag that matches `version` in `pyproject.toml` publishes to PyPI through a trusted publisher (workflow `release.yml`, environment `pypi`).

## Data sources and constraints

- **SteamDB:** no public API and forbids scraping; don't add a SteamDB scraper.
- **SteamSpy** (`steamspy.com/api.php?request=appdetails`): per-game details (tags with votes, owners, developer, price). ~1 request/sec. Its `request=tag` lists missed most games (Tag searches above), so nothing uses them since Nov 2026. Its tag names are older than Steam's: game panels show them, and `config.STEAMSPY_TAG_NAMES` maps renamed ones (Roguelite is "Rogue-lite") back to Steam's for searching; redo that list (query every Steam tag) if Steam renames tags.
- **Steam store:** `api/appdetails?appids=` (type, price, categories) and `appreviewhistogram/{appid}` (monthly up/down rollups).
- **Steam store search** (`sources/steam_search.py`, every tag search): `search/results/?tags=<id>,<id>&sort_by=Reviews_DESC&infinite=1`, JSON whose `results_html` rows carry the appid, title, "N% of the M user reviews" and `data-price-final` (cents). It can't sort by review count, so a tag is read page by page (100 rows); sorted by review score it leaves out games without one (under 10 reviews), about a third of the pages, and the list is cached 7 days (`TTL_TAG_SEARCH`). It answers 429 after ~30 pages at 1.5 s, so `URL_INTERVAL` paces it at 3 s/page and a 429 retries with 10–60 s waits; Deckbuilding (19 pages) takes ~1 min the first time. It parses HTML: `test_parse_search_page` pins the format.
- **Every rated game** (`steam_search.rated_games`; score, Markets, backtests): `api.steampowered.com/IStoreQueryService/Query/v1` (no key, `input_json`), 1,000 games per request, ~142 requests. Gotchas: only `sort: 2` (by appid) keeps its order between requests (the default repeated a third of the games); `summary_language_specific` is the English count the search shows; the search hides games with content descriptors 3 and 4, so `parse_query` drops them; "Early Access" is in fewer games' first tags than in the search (`docs/measurements.md`).
- **Review texts:** `store.steampowered.com/appreviews` redirects to the homepage since about Oct 2026; use `api.steampowered.com/IUserReviewsService/GetAppReviews/v1/` (no key, parameters in `input_json`). Gotchas: `review_type` is numeric (1 = positive, 2 = negative; strings are silently ignored), so is `filter` (0 = most helpful, 1 = newest; "recent" is ignored), and `day_range` must be 0 for all-time results (the default is 30 days; `filter:"all"` is capped at 365).
- **Regional prices:** `api/appdetails?appids=<id>&cc=<country>&filters=price_overview` (`steam_store.regional_price`). Prices are in hundredths for every currency (JPY 148000 = ¥1,480); a free game answers `data: []`; `initial_formatted` is empty without a discount, so the panel shows `final_formatted`. Argentina, Turkey, Azerbaijan and Pakistan answer in regional USD.
- **Exchange rates:** `open.er-api.com/v6/latest/USD` (`sources/exchange.py`; free, no key, daily, cached `TTL_EXCHANGE_RATES`). Its terms ask for a credit link.
- Don't spoof browser User-Agents.

## Gotchas

- The Windows console uses code page cp1254. Rich output must keep **ASCII symbols** (`>=`, `-`, `x`, not `≥`, `–`, `×`), or printing raises `UnicodeEncodeError`. Turkish letters (ç ğ ı ö ş ü İ, also â) are in cp1254 and print fine. The web catalog can use any symbol (`≥`, `→`).
