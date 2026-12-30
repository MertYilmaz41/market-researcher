<img src="logo/mark.svg" alt="" width="72" align="left">

# Market Researcher

Find underserved Steam audiences: games people clearly wanted, but that disappointed them.

![Market Researcher: a Colony Sim search, with the ranking and one game's details](docs/screenshot.png)

> **Proven Demand + Poor Execution = High Opportunity**

Based on [Code Monkey](https://www.youtube.com/@CodeMonkeyUnity)'s Underserved Audience method: look for genres where players bought a game in large numbers but were let down by how it was made, then build the better version.

## What it does

- **Discovers** games in one or more tags (e.g. *Job Simulator*, or *Crafting + Survival*) with many reviews but a low rating (5–70% positive).
- **Compares markets:** ranks every Steam tag by how often its games from 2–4 years ago became hits: in a backtest, new games did better in such tags. Each search also measures the tag's **track record** exactly: how many of its games from 2–4 years ago became hits.
- **Estimates sales and revenue** with the Box Method (reviews × 30–100).
- **Uses Steam's own review numbers** for analyzed games (the store page's "All Reviews"). Reviews from review-bomb periods count toward demand but not toward % positive.
- **Flags misleading numbers:** review bombs, sudden review spikes (a sale, an update, a streamer), deep discounts, very cheap prices, online multiplayer, niche audiences and AAA expectations. It also flags fading demand (few reviews lately) and games that are already improving (rated much better in the last 12 months).
- **Mines reviews:** what players complain about (bugs, controls, UI, content, performance, abandonment, price and pay-to-win, cheaters, ...), whether each complaint is still common lately, real quotes and a design pillar for each, plus what players love about the game. It reads both the most helpful and the newest reviews.
- **Ranks games** by an opportunity score: how often the game's similar games became hits, the one thing a backtest over 12,000 games found to predict how new games in a niche do. Hover a score to see exactly how it was calculated.
- **Remembers runs:** every search is saved, and a rerun shows which scores went up or down. Export a Markdown report or CSV.
- **English or Turkish interface:** web UI, command line and reports. Review analysis stays English.

## Installation

### Requirements

**Needed:**

- **An operating system uv supports:** Windows 10 or newer (x86_64), macOS 13 Ventura or newer, or a 64-bit Linux. The installer below brings everything else, including Python 3.13.
- **An internet connection:** the app reads its data from Steam and SteamSpy while it runs.
- **A current web browser:** the interface opens in your browser and needs import maps: Chrome or Edge 89+, Firefox 108+, Safari 16.4+.
- **Disk space:** about 250 MB for the app and its Python, plus the data cache, which grows with use (often a few hundred MB; the cache button at the top right shows its size and cleans it).

**Optional, for the AI summaries:** [Ollama](https://ollama.com) and about 8 GB of disk for its model; see [below](#optional-local-ai-for-the-summaries).

### One command

**Windows** (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/MertYilmaz41/market-researcher/main/install.ps1 | iex"
```

**macOS / Linux:**

```sh
curl -LsSf https://raw.githubusercontent.com/MertYilmaz41/market-researcher/main/install.sh | sh
```

This installs [uv](https://docs.astral.sh/uv/) if you don't have it, then the app with its own Python 3.13 (nothing else on your system changes). On Windows it also puts a **Market Researcher** shortcut on the desktop. Start the app with the shortcut or by typing `market-researcher`: it opens in your browser. The same `mr` commands described below work too (`mr report --tag ...`). Run the command again to update. No API keys are needed.

To remove it: `uv tool uninstall market-researcher` (and delete the shortcut). Your saved runs stay in `~/.local/share/market-researcher`.

### From the source code

For development, or to change the code. You need [uv](https://docs.astral.sh/uv/); it installs Python 3.13 by itself.

```powershell
# 1. Install uv (Windows; for macOS/Linux see https://docs.astral.sh/uv/)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 2. Download the code (or download the ZIP from GitHub and unpack it)
git clone https://github.com/MertYilmaz41/market-researcher.git

# 3. Install dependencies, from the project folder
cd market-researcher
uv sync

# 4. Optional: check that everything works
uv run pytest -q
```

## Usage

**Start the web UI.** It opens http://localhost:8501 in your browser. To stop it, close its window or press Ctrl+C in the terminal.

- Installed with the one command: use the **Market Researcher** desktop shortcut (Windows), or type `market-researcher`.
- From the source code: double-click **`Market Researcher.bat`** (Windows), or run `uv run mr ui` in the project folder.

Click the search box at the top and tick one or more Steam tags (up to 5; typing only filters the list). Games must have all the ticked tags. The button under the title shows the current **filters**; click it to change them (or pick a preset: Default, Proven demand, Quick look). Press **Search**. The page remembers your tags and filters for next time. While a search runs, each game appears as it is checked and scored; the first run of a tag takes about 30 seconds, and you can cancel it at any time.

- **List | Map:** the switch above the results shows the ranking as a list or as the opportunity map. The page remembers your choice.
- **Opportunity map:** each bubble is a game. Left–right is demand (reviews) and height is dissatisfaction (% positive). Size is estimated revenue and color is the score (violet = its similar games often became hits). Click a bubble to inspect it.
- **Market sentence:** under the title, how many of the tag's games with demand leave players disappointed, how many please them (85%+ positive), and the unmet share. A second line shows the tag's track record once it is measured (a few minutes the first time).
- **AI summary (optional):** the AI button under the title opens the summary; press **Write summary** and a local AI model reads the ranking and writes what players love, the complaints the games share, what a better game would do, and the caveats. Each point names the games it rests on; click one to open it. It takes about a minute, is saved with the run, and needs [Ollama](#optional-local-ai-for-the-summaries).
- **Ranking:** rank, game, score, biggest complaint and estimated revenue; a ⚠ −N badge marks games that lost points to risks. The first 8 show; **Show N more** lists the rest. ▲/▼ shows score changes since your previous run with the same tags and filters. Download the **Report (.md)** or the **CSV** above the list.
- **Details panel:** opens on the right when you click a row or a bubble (on a narrow window it fills the screen), and closes with × or Esc. **Overview** has the score with a one-line why, the rating, reviews, last 12 months and estimated revenue, the top complaints with a quote, the risks that cost points, what players love and the game's tags (click one to search that tag). **Complaints** has every complaint category with trends, design pillars and quotes. **Summary** (optional, needs Ollama) has the local AI model read one game in about 20 seconds: why players are unhappy, what a better game would do, and complaints that fit none of the categories (e.g. the story, server problems), each with a quote. **History** has the monthly review chart and every risk check, passed or not.
- **What a term means:** every project-specific word (Fixability, Unmet share, Est. revenue, ...) has a small **i** next to it; hover or tap it for a one- or two-sentence explanation.
- **How it works:** the button at the top right explains the method, the filters, the score, the map and how accurate the complaint detection is, and lists every term and risk.
- **Score card:** hover or focus any score to see how many of its similar games (sharing 2 of its first 3 tags, released 4 to 2 years ago) became hits, each risk penalty and why. Demand, dissatisfaction and fixability are shown there too, but not counted: in the backtest they added nothing. The first search reads every rated Steam game for this in the background (about 4 minutes, then a week from the cache); scores fill in when it's done.
- **Markets:** pick **Markets** in the top bar and press **Build market ranking** to rank every tag (about 4 minutes the first time, since it reads every rated game on Steam; then a week from the cache). A tag there counts the games that have it among their first 7 tags, so it shows fewer games than searching it. Find a tag by name, or show the small ones too. Click a tag to search it.
- **Shortlist:** press **Shortlist** in the details panel to keep a game. The **Shortlist** view shows the starred games with the score they had when you starred them; add a note to each, or download the list as CSV. It stays after a restart and a cache clear.
- **Past searches:** click the empty search box to reopen any earlier search or market ranking, even after a restart.
- **One game:** paste an AppID or a Steam store link into the search box and press Enter; the game opens in the details panel.
- **Language and theme:** **EN | TR** at the top right switches between English and Turkish (the whole interface, including messages and the score card); the moon | sun switch next to it picks the dark or light theme. The page follows your system theme until you pick one, then remembers it.

**Command line.** The examples are written for the source code. If you installed with the one command, leave out `uv run`: type `mr report --tag "Job Simulator"`.

```powershell
uv run mr discover --tag "Job Simulator"           # list candidate games
uv run mr discover -t Crafting -t Survival         # games with all of these tags
uv run mr analyze 1330660                          # deep dive on one game (Steam AppID)
uv run mr analyze 1330660 --summary                # plus the game summary (needs Ollama)
uv run mr report --tag "Job Simulator"             # rank a tag, writes reports/job-simulator.md
uv run mr markets --top 30                         # rank every tag by well-served games
uv run mr report --tag "Job Simulator" --summary   # plus the opportunity summary (needs Ollama)
uv run mr runs                                     # saved runs (also in the web UI's past searches)
uv run mr --lang tr report --tag "Job Simulator"   # Turkish output and report
```

| Option | Example |
|---|---|
| Several tags (games must have all) | `-t Crafting -t Survival` |
| Minimum reviews | `--min-reviews 500` |
| % positive range | `--rating 20-60` |
| Games analyzed in a report | `--max-games 25` |
| Reviews read per game | `--reviews 300` |
| Report file | `--out my-report.md` |
| Language (`en` or `tr`, before the command) | `mr --lang tr ...`, or set `MR_LANG=tr` |
| Ignore cached data | `--no-cache` |
| Clear the cache | `uv run mr cache clear` |
| Help | `uv run mr --help`, `uv run mr report --help` |

After the first run of a tag, data comes from the cache in `~/.cache/market-researcher` (refreshed daily; a tag's game list, SteamSpy's game details and the tag list weekly). Saved runs are kept separately in `~/.local/share/market-researcher`, so clearing the cache keeps them.

### Optional: local AI for the summaries

The opportunity summary and the game summaries are written on your own computer by [Ollama](https://ollama.com) with the free `gemma4:12b` model (about 8 GB; a GPU with 12 GB+ of memory keeps it fast; Ollama 0.22 or newer). Nothing is sent to an online service. Everything else works without it.

```powershell
winget install Ollama.Ollama
ollama pull gemma4:12b
```

Treat the summaries as a first draft: check each point against the games and quotes it names.

## Tech stack

| Layer | Built with |
|---|---|
| **Language & tooling** | [Python 3.13](https://www.python.org/), managed with [uv](https://docs.astral.sh/uv/) (dependencies, virtual env, the `mr` and `market-researcher` commands) |
| **Installation** | `install.ps1` / `install.sh` install the app as a [uv tool](https://docs.astral.sh/uv/concepts/tools/) with its own Python; packaged with `uv_build`, released to PyPI by a GitHub Actions workflow on version tags |
| **Command line** | [Typer](https://typer.tiangolo.com/) for commands and options, [Rich](https://rich.readthedocs.io/) for colored tables and progress |
| **Web server** | [FastAPI](https://fastapi.tiangolo.com/) on [Uvicorn](https://www.uvicorn.org/), bound to `127.0.0.1`. Long searches run as background jobs that the page polls |
| **Frontend** | Plain HTML, CSS and JavaScript ES modules, with **no build step and no framework**. The map is hand-drawn SVG, so the page needs nothing from a CDN |
| **Data models** | [Pydantic](https://docs.pydantic.dev/) for games, analyses, API payloads and saved runs |
| **HTTP** | [httpx](https://www.python-httpx.org/) with [tenacity](https://tenacity.readthedocs.io/) retries, per-host rate limiting and a SQLite response cache, so repeated runs barely touch Steam |
| **Storage** | [SQLite](https://www.sqlite.org/) (Python's built-in `sqlite3`): one database for the HTTP cache, a separate one for saved runs and the shortlist |
| **Review mining** | Regex keyword lexicon with negation handling and phrase counting. No ML dependencies; accuracy is measured against hand-labeled reviews |
| **Local AI (optional)** | [Ollama](https://ollama.com/) running `gemma4:12b` on your own machine, used only for the written summaries |
| **Reports** | [Jinja2](https://jinja.palletsprojects.com/) Markdown templates, plus CSV export |
| **Languages** | A small built-in English/Turkish i18n layer (Python and JS), with tests that fail if any text lacks a translation |
| **Testing & CI** | [pytest](https://pytest.org/) (unit, API and miner-accuracy tests), [Playwright](https://playwright.dev/python/) browser tests, plus a check that the built package installs and starts, run by GitHub Actions on every push |

```
SteamSpy / Steam APIs ──► HttpClient (rate limit, retry, SQLite cache)
                              │
                              ▼
            discover ─► verify "games only" ─► analyze each game
                                                 ├─ risk checks
                                                 ├─ review mining
                                                 ├─ Box Method revenue
                                                 └─ opportunity score
                              │
              ┌───────────────┼────────────────┐
              ▼               ▼                ▼
        CLI (Typer)    Web UI (FastAPI)   Markdown / CSV report
                              │
                     Ollama summaries (optional)
```

## Data sources

- [SteamSpy](https://steamspy.com/api.php): per-game details (tags, owners). Its tag lists miss most games, so the app no longer uses them for searches or Markets.
- Steam Store: its search (every tag's games), its store query API (every rated game, for the score and Markets), game details, the monthly review histogram, the tag list.
- Steam `IUserReviewsService/GetAppReviews`: review texts and the official review totals.

The app runs on your own computer and asks these services directly, from your own connection: there is no server in between and no API key. It paces its requests (about one per second per site, slower for the store search) and caches the answers, so a repeated search barely touches them. Please keep it that way if you change the code. Some of these endpoints are undocumented and can change without notice; a weekly test (`tests/test_live.py`) checks that they still answer as expected.

Market Researcher is an independent project. It is not affiliated with or endorsed by Valve or SteamSpy. Steam and the Steam logo are trademarks of Valve Corporation.

## Is the method proven? A tool for exploring, not a forecast

The method assumes that where many players are unhappy, a better game will do well. The tool was tested against history to see if that holds at the market level (`uv run python -m market_researcher.backtest --all`, report in `reports/backtest.md`):

- **How:** for 357 Steam tags, each tag's unmet share (underserved games / (underserved + well-served games)) was rebuilt as it was in January 2019, 2020, 2021 and 2022 from monthly review histories (72,000 games, every rated game on Steam, Nov 2026). Then the games released in the next 24 months were followed. A *hit* is a new game with 500+ reviews at 80%+ positive in its first two years; *sold* is 500+ reviews at any rating.
- **The rule, fixed before the results were seen:** the unmet share counts as a predictor only if tags with a higher share had more hits, beyond chance, also with market size held fixed, and the top fifth's hit rate was at least 1.25× the bottom fifth's.
- **Result: it did not hold.**

  | Tags by unmet share (fifths) | Lowest | 2 | 3 | 4 | Highest |
  |---|---|---|---|---|---|
  | Hit rate (500+ reviews, 80%+ positive) | 10.2% | 9.5% | 9.0% | 9.8% | 10.9% |
  | Sold rate (500+ reviews) | 11.9% | 11.8% | 12.5% | 14.9% | 18.4% |

  The correlation of unmet share with the hit rate was +0.03 (95% interval −0.06 to +0.13): no link. With the sold rate it was +0.30 (+0.21 to +0.38).
- **What it means:** where the unmet share is high, players keep buying new games of that kind, so the demand is real. But the new games disappointed them about as often as the old ones; few of them were rated well. A high unmet share tells you where to look, not that a new game there will succeed. Making the better game is still on you.
- **Other measures, written down before they were measured:** only one predicted hits: the tag's earlier games' hit rate (released 2–4 years before; correlation +0.47, top fifth 13.3% vs bottom fifth 5.9%, and +0.51 on 2023–2024). New games did well where earlier games had done well. The number of well-served games and market size, which an earlier run on SteamSpy's incomplete tag lists had found predictive, did not hold on the complete data. The Markets view is ranked by an estimate of the first that needs no review histories (games by store date, and how many are now hits; it matches the exact measure closely), and each tag search measures it exactly as the tag's track record (it reads one review history per game, so the first time takes a few minutes, up to about 20).

So read the unmet share as a **filter for exploring**: it narrows thousands of tags down to the ones worth a closer look. Then read the complaints and quotes of the games themselves. The per-game score was tested too (`game_backtest.py`): how unhappy a game's players were predicted nothing, so the score now counts how often its similar games became hits, which did (top fifth 13.6% new hits vs 5.6%). The complaint mining was not tested against later success, and a score describes the evidence rather than promises an opportunity. It also has known biases (games removed from Steam are missing, tags are today's), listed in the report.

## Limitations

- **The unmet share is not a proven predictor:** see [above](#is-the-method-proven-a-tool-for-exploring-not-a-forecast).
- **Revenue is a rough estimate:** what is left after VAT, refunds and Steam's cut, before discounts, the publisher's share and income tax. Reviews in Turkish, Chinese, Russian, Brazilian Portuguese, Korean and Japanese count at that region's price. Against 23 games whose developers disclosed their sales, reviews × 45 was within 1.5× of the real number of copies for 57% of them and within 2× for 61% (`python -m market_researcher.boxcheck`).
- **Review mining is keyword-based and English-only.** On hand-labeled reviews from games it was never tuned on, it finds 64% of complaints, and 80% of what it reports is right. Read the quotes, not just the percentages.
- **No price history:** only the current price is checked for deep discounts.
- **Search results count English reviews only** (Steam's store search shows those) until a game is analyzed; analyzed games use all languages.

## Test data

`tests/fixtures/` holds about 1,750 short excerpts of public Steam reviews, labeled by hand, by the author and by Claude (each row says which), to measure how accurate the complaint detection is. They are kept only for that; the labeling rules are in `tests/fixtures/LABELING.md` (Turkish). If you wrote one of these reviews and want it removed, open an issue.

## Credits and license

Thanks to [Code Monkey](https://www.youtube.com/@CodeMonkeyUnity): the idea for this tool comes from his "Underserved Audience" method (proven demand + poor execution = opportunity). This project only automates the method.

Released under the [MIT License](LICENSE).
