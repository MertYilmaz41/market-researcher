"""Defaults for the Underserved Audience method."""

from pathlib import Path

# Step 1: games must have every picked tag. Each tag is one SteamSpy request (~1 s), and more than
# about 3 tags rarely leaves any games.
MAX_TAGS = 5

# SteamSpy's names for renamed Steam tags. Game panels show SteamSpy's tag names (steamspy.game_details);
# a click on one searches Steam's name (pipeline.tag_games). Found by querying every Steam tag (Nov 2026).
STEAMSPY_TAG_NAMES = {
    "Roguelike": "Rogue-like",
    "Roguelite": "Rogue-lite",
    "Base Building": "Base-Building",
    "Puzzle Platformer": "Puzzle-Platformer",
    "eSports": "e-sports",
    "Cult": "Cult Classic",
}
# Demand filter (step 2)
MIN_REVIEWS = 100
IDEAL_REVIEWS = 500

# Satisfaction filter (step 3): % positive
MIN_RATING = 5.0
MAX_RATING = 70.0

# Market view (market.py): a demand game at >= this % positive already serves its players well
WELL_SERVED_RATING = 85
# A tag's track record (pipeline.track_record) reads one review histogram per game with 10+ reviews; the
# backtest only measured tags with up to this many such games, so bigger ones aren't measured (~20 min at most).
TRACK_MAX_GAMES = 800
# It skips games the store says were released this many months before its window opens: the store date is
# the same as or later than the first review (Early Access), so those can't be entrants (docs/measurements.md).
TRACK_RELEASE_MARGIN = 3
LOW_GAP = 0.30  # under 30% of rated demand games underserved: "already well served" notice

# Box Method review -> sales multipliers
BOX_LOW = 30
BOX_MID = 45
BOX_HIGH = 100

# Revenue: reviews in these languages count at that country's price, all others at the US price. Only
# languages that point to one much cheaper country; each costs one review request per game. European
# languages stay out: their prices are close to the US one (#50, docs/measurements.md).
LANGUAGE_COUNTRIES = {"turkish": "tr", "schinese": "cn", "russian": "ru", "brazilian": "br",
                      "koreana": "kr", "japanese": "jp", "tchinese": "tw"}
MIN_LANGUAGE_SHARE = 0.02  # a smaller share hardly moves the average price: not worth a price request

# What Steam takes off before it pays out (boxmethod.estimate). VAT rates on top of the price before tax, from
# Steam's table (partner.steamgames.com/doc/finance/taxfaq, Dec 30 2026); Brazil isn't in it: none collected.
LANGUAGE_VAT = {"turkish": 0.20, "schinese": 0.06, "russian": 0.22, "brazilian": 0.0,
                "koreana": 0.10, "japanese": 0.10, "tchinese": 0.05}
OTHER_TAX_SHARE = 0.085  # of the price, for all other reviews: GameDiscoverCo's average over a game's countries
REFUND_SHARE = 0.10  # GameDiscoverCo's 2025 survey: median 9.5%, average 10.8%
STEAM_CUTS = [(10_000_000, 0.30), (50_000_000, 0.25), (float("inf"), 0.20)]  # (revenue up to, Steam's share)

# Cache
CACHE_DIR = Path.home() / ".cache" / "market-researcher"
CACHE_DB = CACHE_DIR / "market_researcher.sqlite"
CACHE_WARN_BYTES = 500 * 10**6  # the web page warns once the cache file is bigger than this
# Saved runs live apart from the cache, so `mr cache clear` keeps them.
DATA_DIR = Path.home() / ".local" / "share" / "market-researcher"
RUNS_DB = DATA_DIR / "runs.sqlite"
TTL_TAG_SEARCH = 7 * 24 * 3600  # a search's game list (steam_search); analysis re-reads each game's reviews
TTL_TAG_NAMES = 7 * 24 * 3600  # the Steam tag catalog rarely changes
TTL_HISTOGRAM = 24 * 3600
TTL_APPDETAILS = 7 * 24 * 3600  # SteamSpy game details
# Steam's appdetails carry the current discount, which drives the deep_discount penalty; Steam sales
# last 1-2 weeks, so a week-old answer could miss a sale or keep one that ended.
TTL_STORE_DETAILS = 24 * 3600
TTL_REVIEWS = 24 * 3600
TTL_EXCHANGE_RATES = 24 * 3600  # open.er-api.com updates its rates once a day

# Regional prices (the game panel, on request): one country per Steam store currency, asked from
# Steam's appdetails with cc=<country>. Argentina, Turkey, Azerbaijan (CIS) and Pakistan (South Asia)
# are priced in regional US dollars. One request each at the store's pace: ~1 min per game the first time.
PRICE_COUNTRIES = [
    "us", "ca", "mx", "br", "ar", "cl", "co", "pe", "uy", "cr",
    "gb", "de", "ch", "no", "pl", "ua", "ru", "kz", "az", "tr",
    "il", "sa", "ae", "qa", "kw", "za", "in", "pk", "id", "my",
    "sg", "ph", "th", "vn", "cn", "hk", "tw", "jp", "kr", "au", "nz",
]

# Review sample for mining: half most helpful (all time), half newest.
# Reviews written after under SHORT_PLAYTIME_MINUTES count SHORT_PLAYTIME_WEIGHT in complaint shares:
# they are mostly real (crash-on-launch) bug reports, so they are down-weighted, not skipped
# (measured on the labeled reviews: 9 of 13 complaints under 30 min were bugs).
SHORT_PLAYTIME_MINUTES = 120
SHORT_PLAYTIME_WEIGHT = 0.5
RECENT_MIN_NEGATIVE = 10  # negative reviews from the last 12 months needed to say if a complaint is still common

# Local LLM via Ollama. It writes the opportunity and game summaries (summary.py). Complaint detection
# with it was measured and not adopted (CLAUDE.md, "Review mining is keyword-only").
LLM_URL = "http://127.0.0.1:11434"  # not localhost: on Windows each new connection to it took ~2 s longer (#15)
LLM_MODEL = "gemma4:12b"  # best of the models measured for the summaries (Nov 2026: summary_eval and a blind read)
SUMMARY_GAMES = 10  # top-ranked games the opportunity summary reads
SUMMARY_CTX = 16384  # context window for the summary request (its evidence is ~5-8k tokens)
GAME_SUMMARY_REVIEWS = 25  # negative reviews with no complaint category that a game summary reads

# Risk heuristics
SPIKE_LAUNCH_PERIODS = 2  # ignore the first N histogram periods (launch is always busy)
SPIKE_MEDIAN_FACTOR = 5.0  # period >= 5x the median period...
SPIKE_MIN_SHARE = 0.10  # ...and holds >= 10% of all reviews
SPIKE_MIN_REVIEWS = 50  # ...and has at least this many reviews
SPIKE_BOMB_NEGATIVE_SHARE = 0.6  # spike with >= 60% negative = review bomb
# A surge of negative reviews is a review bomb too, even when positive reviews rose with it or the period is a
# small part of a big game's reviews (Big Walk, Nov 2026: 599 negative in a week, usually ~46). Measured on
# 1,901 games: catches 10 of 10 known bombs, flags 1.3% of random games (docs/measurements.md).
NEG_SPIKE_MIN = 50  # period with >= 50 negative reviews...
NEG_SPIKE_FACTOR = 10.0  # ...>= 10x the median period's negatives...
NEG_SPIKE_SHARE_FACTOR = 2.0  # ...and a negative share >= 2x that of all other periods
DEEP_DISCOUNT_PERCENT = 75
CHEAP_PRICE_USD = 1.0
NETCODE_CATEGORY_IDS = {
    20: "MMO",
    27: "Cross-Platform Multiplayer",
    36: "Online PvP",
    38: "Online Co-op",
}
NICHE_TAGS = {"VR", "Hentai", "Sexual Content", "NSFW", "Nudity", "Visual Novel", "Otome"}
SCOPE_MIN_SHARE = 0.10  # AAA comparisons in >= 10% of negative reviews
FADING_SHARE = 0.05  # < 5% of all reviews in the last 12 months...
FADING_MIN_AGE_YEARS = 2  # ...for a game at least this old = fading demand
RECOVERED_MIN_RECENT = 50  # reviews in the last 12 months needed to judge the recent rating (30 is +-17 points of noise)
RECOVERED_DELTA = 15  # ...which must beat the all-time rating by this many points (or reach MAX_RATING)
HARD_TAGS = {"Physics", "Open World", "MMORPG", "Massively Multiplayer"}

# Opportunity score (#12): the hit rate of the game's similar games released 48-24 months ago (peers.py), x100 /
# PEER_RATE_FULL, minus risk penalties. Demand, dissatisfaction and fixability are shown but not counted: in the
# game-level backtest none of them added to it. Until Nov 23 2026 it was demand x dissatisfaction.
PEER_RATE_FULL = 0.25  # this hit rate or more scores 100 (~p98 of games with 100+ reviews; the median, 9%, scores ~37)
MIN_PEERS = 10  # fewer similar games: "too few to tell", no score
TTL_PEERS = 24 * 3600  # the server rebuilds its similar-games index this often (the list itself is cached a week)
SCORE_VERSION = 5  # in runs.compare_key: runs scored by the old formula aren't compared with new ones
DEMAND_LOG_MIN = 1.5  # log10(reviews) mapped to 0 (~32 reviews)
DEMAND_LOG_MAX = 4.0  # ...and to 1 (10,000 reviews)
DEFAULT_FIXABILITY = 0.5  # when reviews couldn't be mined
RISK_PENALTIES = {  # points subtracted per flag; review bombs are handled via adjusted rating
    "streamer_spike": 10,
    "deep_discount": 10,
    "cheap_price": 10,
    "netcode": 15,
    "niche": 10,
    "scope_unrealistic": 10,
    "hard_tech": 5,
    "fading_demand": 10,
    "recovered": 20,
}
RISK_LABELS = {  # how flags are named in the UI (English; i18n_tr has the Turkish)
    "review_bomb": "Review bomb",
    "rating_without_spikes": "Rating without spikes",
    "unlisted": "No store page",
    "not_game": "Not a game",
    "streamer_spike": "Review spike",
    "deep_discount": "Deep discount",
    "cheap_price": "Very cheap",
    "netcode": "Online multiplayer",
    "niche": "Niche audience",
    "scope_unrealistic": "AAA expectations",
    "hard_tech": "Hard tech",
    "fading_demand": "Fading demand",
    "recovered": "Already improved",
}
EXCLUDE_FLAGS = {"not_game"}

USER_AGENT = "market-researcher/0.1 (hobby market research CLI)"

# Games analyzed in parallel. Each host is still rate-limited (http.HOST_INTERVAL); parallel games
# keep every host busy and stop one slow request from holding up the whole run.
ANALYZE_WORKERS = 4
