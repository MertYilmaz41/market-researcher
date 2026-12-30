import json
from pathlib import Path

import httpx
import pytest

from market_researcher import risk
from market_researcher.cache import Cache
from market_researcher.http import HttpClient
from market_researcher.models import AppDetails, Game, HistPoint
from market_researcher.sources import steam_store
from market_researcher.sources.steamspy import parse_game

FIX = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text())


def game(**kw):
    base = dict(appid=1, name="X", positive=100, negative=100, price_cents=999, initial_price_cents=999)
    return Game(**(base | kw))


def flat_hist(n=12, per=100, up_share=0.5):
    return [HistPoint(date=i * 2_600_000, up=int(per * up_share), down=per - int(per * up_share)) for i in range(n)]


# --- parsers on real responses ---

def test_parse_app_details_real():
    d = steam_store.parse_app_details(2336220, load("appdetails_2336220.json"))
    assert d.type == "game" and d.price_final_cents == 1599
    assert 38 in d.category_ids  # Online Co-op


def test_parse_app_details_unlisted():
    assert steam_store.parse_app_details(5, {"5": {"success": False}}) is None


def test_parse_histogram_real():
    hist = steam_store.parse_histogram(load("histogram_2336220.json"))
    assert len(hist) == 34 and hist[3].down == 5829


def test_steamspy_empty_tags_list():
    assert parse_game({"appid": 1, "name": "A", "tags": []}).tags == {}


# --- spikes ---

def test_feed_the_cups_review_bomb_detected():
    flags = risk.check_spikes(steam_store.parse_histogram(load("histogram_2336220.json")))
    codes = [f.code for f in flags]
    assert "review_bomb" in codes and "2024-05" in flags[0].message
    without = next(f for f in flags if f.code == "rating_without_spikes")
    assert "% positive" in without.message


def test_negative_surge_is_a_review_bomb_even_when_positive_reviews_rose():
    # Big Walk, Nov 2026: weekly negatives ~40, then 599 in a week that is 7% of all reviews, 19% negative
    hist = [HistPoint(date=0, up=8799, down=758), HistPoint(date=1, up=7162, down=322)]
    hist += [HistPoint(date=2 + i, up=1500, down=40) for i in range(12)]
    hist.append(HistPoint(date=99 * 86400 * 30, up=2602, down=599))
    flags = risk.check_spikes(hist)
    assert [f.code for f in flags] == ["review_bomb", "rating_without_spikes"]
    assert "599 negative reviews" in flags[0].message
    assert risk.rating_without_bombs(hist) > 100 * sum(p.up for p in hist) / sum(p.total for p in hist)


def test_one_huge_negative_period_cannot_hide_behind_itself():
    # HELLDIVERS 2, May 2024: the bomb month outweighs all others, so it can't be in its own baseline
    hist = [HistPoint(date=i, up=u, down=d) for i, (u, d) in enumerate(
        [(119827, 40360), (98970, 16423), (45283, 6147), (114571, 228757), (8762, 1872), (4573, 873),
         (5011, 1744), (4448, 489), (13175, 786)])]
    assert [p.down for p in risk.bomb_periods(hist)] == [228757]


def test_long_stretch_of_complaints_is_not_a_bomb():
    # Call of Duty: Ghosts, 2014: a year of ~50% negative months is the game's own record, not a spike
    hist = [HistPoint(date=0, up=900, down=600), HistPoint(date=1, up=200, down=150)]
    hist += [HistPoint(date=2 + i, up=150, down=150) for i in range(12)]
    hist += [HistPoint(date=20 + i, up=10, down=9) for i in range(40)]
    assert risk.bomb_periods(hist) == []


def test_flat_history_no_spike():
    assert risk.check_spikes(flat_hist()) == []


def test_launch_window_ignored():
    hist = flat_hist()
    hist[0] = HistPoint(date=0, up=5000, down=100)
    assert risk.check_spikes(hist) == []


def test_game_younger_than_launch_window_has_no_spikes():
    # AppID 5285160, Nov 2026: one histogram period crashed median() on an empty list
    hist = [HistPoint(date=0, up=40, down=12)]
    assert risk.check_spikes(hist) == []


def test_positive_spike_is_streamer_warning():
    hist = flat_hist()
    hist[6] = HistPoint(date=hist[6].date, up=3000, down=200)
    assert [f.code for f in risk.check_spikes(hist)][0] == "streamer_spike"


# --- discount, complexity, niche, listing ---

def details(**kw):
    base = dict(appid=1, type="game", name="X", price_initial_cents=1999, price_final_cents=1999)
    return AppDetails(**(base | kw))


def test_deep_discount_and_cheap_price():
    flags = risk.check_discount(game(), details(price_final_cents=49, discount_percent=90))
    assert {f.code for f in flags} == {"deep_discount", "cheap_price"}
    assert risk.check_discount(game(), details()) == []


def test_free_game_not_flagged_cheap():
    assert risk.check_discount(game(price_cents=0), details(price_final_cents=0, is_free=True)) == []


def test_netcode_only_for_online_categories():
    assert risk.check_complexity(details(category_ids=[2, 9, 24]), {}) == []  # single-player, local co-op
    assert risk.check_complexity(details(category_ids=[38]), {})[0].code == "netcode"


def test_niche_and_hard_tags():
    assert risk.check_niche({"VR": 100, "Cooking": 90})[0].code == "niche"
    assert risk.check_complexity(None, {"Physics": 5})[0].code == "hard_tech"


def test_listing_checks():
    assert risk.check_listing(None)[0].code == "unlisted"
    assert risk.check_listing(details(type="dlc"))[0].code == "not_game"
    assert risk.check_listing(details()) == []


# --- review paging ---

def test_reviews_paging_stops_at_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("market_researcher.http.time.sleep", lambda s: None)
    pages = {"*": "c1", "c1": "c2", "c2": "c2"}
    seen = []

    def handler(request):
        q = json.loads(request.url.params["input_json"])
        seen.append(q)
        cur, n = q["cursor"], q["num_per_page"]
        revs = [{"recommendationid": f"{cur}-{i}", "review": "bad", "voted_up": False} for i in range(n)]
        return httpx.Response(200, json={"response": {"cursor": pages[cur], "reviews": revs}})

    http = HttpClient(cache=Cache(tmp_path / "c.sqlite"), transport=httpx.MockTransport(handler))
    counts = []
    got = steam_store.reviews(http, 1, limit=250, on_page=counts.append)
    assert counts == [100, 200, 250]  # after each page, capped at the limit
    assert len(got) == 250 and len({r.recommendation_id for r in got}) == 250
    # numeric review_type and all-time range are what the new endpoint needs
    assert all(q["review_type"] == 2 and q["day_range"] == 0 and q["filter"] == 0 for q in seen)
    seen.clear()
    steam_store.reviews(http, 1, limit=10, order="recent")
    assert seen[0]["filter"] == 1  # numeric: the string "recent" is ignored by the API


def test_reviews_redirect_is_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr("market_researcher.http.time.sleep", lambda s: None)
    handler = lambda r: httpx.Response(302, headers={"location": "https://store.steampowered.com/"})
    http = HttpClient(cache=Cache(tmp_path / "c.sqlite"), transport=httpx.MockTransport(handler))
    with pytest.raises(RuntimeError, match="redirected"):
        steam_store.reviews(http, 1)


# --- recent demand ---------------------------------------------------------------------------

NOW = 1_800_000_000  # fixed "now" so the 12-month window is deterministic
MONTH = 31 * 24 * 3600  # 12 of these fit in a year, 13 do not


def _months(counts: list[int]) -> list[HistPoint]:
    """One point per month, oldest first, ending this month."""
    n = len(counts)
    return [HistPoint(date=NOW - (n - 1 - i) * MONTH, up=c, down=0) for i, c in enumerate(counts)]


def test_recent_activity_counts_last_12_months():
    hist = _months([100] * 24 + [5] * 12)
    recent, total, age = risk.recent_activity(hist, NOW)
    assert (recent, total) == (60, 2460)
    assert 2.9 < age < 3.0


def test_old_quiet_game_is_fading():
    flags = risk.check_fading(_months([500] * 36 + [1] * 12), NOW)
    assert [f.code for f in flags] == ["fading_demand"]
    assert "0.1%" in flags[0].message  # 12 of 18,012 reviews


def test_young_or_active_game_is_not_fading():
    assert risk.check_fading(_months([500] * 6 + [1] * 12), NOW) == []  # under 2 years old
    assert risk.check_fading(_months([100] * 36 + [50] * 12), NOW) == []  # still busy
    assert risk.check_fading([], NOW) == []


def test_fading_demand_costs_points():
    from market_researcher import scoring
    g = Game(appid=1, name="x", positive=4000, negative=4000, price_cents=999)
    flag = risk.check_fading(_months([500] * 36 + [1] * 12), NOW)
    assert scoring.score(g, flag, None).penalty == 10


def test_reviews_use_playtime_at_review():
    data = {"reviews": [
        {"recommendationid": "1", "review": "x", "author": {"playtime_forever": 900, "playtime_at_review": 25}},
        {"recommendationid": "2", "review": "y", "author": {"playtime_forever": 900}},
    ]}
    assert [r.playtime_minutes for r in steam_store.parse_reviews(data)] == [25, 900]


def test_review_sample_mixes_helpful_and_newest(monkeypatch):
    from market_researcher import pipeline
    from market_researcher.models import Review

    calls = []

    def reviews(http, appid, kind, limit, order="all", on_page=None):
        calls.append((order, limit))
        ids = ["a", "b", "c"] if order == "all" else ["c", "d"]  # "c" is in both
        return [Review(recommendation_id=i, text=i, voted_up=False) for i in ids][:limit]

    monkeypatch.setattr(steam_store, "reviews", reviews)
    got = pipeline.review_sample(None, 1, "negative", 5)
    assert calls == [("all", 3), ("recent", 2)]
    assert [r.recommendation_id for r in got] == ["a", "b", "c", "d"]


# --- official review numbers -----------------------------------------------------------------

def test_parse_review_summary():
    data = {"response": {"query_summary": {"total_positive": 928, "total_negative": 532, "total_reviews": 1460}}}
    assert steam_store.parse_review_summary(data) == (928, 1460)
    assert steam_store.parse_review_summary({"response": {"query_summary": {"total_reviews": 0}}}) is None
    assert steam_store.parse_review_summary({}) is None


def test_review_summary_asks_for_all_languages(tmp_path, monkeypatch):
    monkeypatch.setattr("market_researcher.http.time.sleep", lambda s: None)
    seen = []

    def handler(request):
        q = json.loads(request.url.params["input_json"])
        seen.append(q)
        total = 11 if q.get("filter_offtopic_activity") == 0 else 4  # off-topic periods included
        return httpx.Response(200, json={"response": {"query_summary": {"total_positive": 3, "total_reviews": total}}})

    http = HttpClient(cache=Cache(tmp_path / "c.sqlite"), transport=httpx.MockTransport(handler))
    assert steam_store.review_summary(http, 7) == (3, 4, 11)
    # without languages=["all"] the summary is English-only
    assert seen[0]["languages"] == ["all"] and seen[0]["num_per_page"] == 0 and seen[0]["day_range"] == 0
    assert "filter_offtopic_activity" not in seen[0] and seen[1]["filter_offtopic_activity"] == 0


def _game(**kw):
    from market_researcher.models import Game

    return Game(appid=1, name="G", positive=kw.pop("positive", 300), negative=kw.pop("negative", 700), **kw)


def test_official_reviews_replace_steamspy(monkeypatch):
    from market_researcher import pipeline

    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (928, 1460, 1460))
    g = pipeline.official_reviews(None, _game(), [])
    assert (g.positive, g.negative, g.rating_source, g.offtopic_reviews) == (928, 532, "steam", 0)
    assert g.steamspy_rating == 30


def test_review_bomb_reviews_count_for_demand_not_rating(monkeypatch):
    from market_researcher import pipeline, scoring

    # Feed the Cups (Nov 2026): 3,527 of 4,855 rated, 11,224 with the review-bomb periods
    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (3527, 4855, 11224))
    g = pipeline.official_reviews(None, _game(), [])
    assert g.offtopic_reviews == 6369 and g.reviews == 11224
    assert round(g.rating) == 73  # 3,527 / 4,855: the bomb doesn't drag the rating down
    assert scoring.demand(g.reviews) > scoring.demand(4855)


def test_official_reviews_fall_back(monkeypatch):
    from market_researcher import pipeline
    from market_researcher.models import HistPoint

    def down(http, appid):
        raise RuntimeError("redirected")

    monkeypatch.setattr(steam_store, "review_summary", down)
    hist = [HistPoint(date=0, up=60, down=40), HistPoint(date=1, up=20, down=0)]
    g = pipeline.official_reviews(None, _game(), hist)
    assert (g.positive, g.negative, g.rating_source) == (80, 40, "histogram")
    g = pipeline.official_reviews(None, _game(), [])
    assert (g.positive, g.rating_source, g.steamspy_rating) == (300, "steamspy", None)


def test_a_far_too_small_steam_summary_gives_way_to_the_histogram(monkeypatch):
    from market_researcher import pipeline
    from market_researcher.models import HistPoint

    # Apex Legends (Nov 2026): Steam's summary said 1,588 reviews, its histogram 1.18 million
    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (1186, 1588, 1588))
    hist = [HistPoint(date=0, up=809_490, down=368_113)]
    g = pipeline.official_reviews(None, _game(), hist)
    assert (g.positive, g.reviews, g.rating_source) == (809_490, 1_177_603, "histogram")
    # a review-bombed game whose rated total is under half of the histogram still uses Steam's numbers
    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (3527, 4855, 11224))
    g = pipeline.official_reviews(None, _game(), [HistPoint(date=0, up=6000, down=5300)])
    assert g.rating_source == "steam" and g.reviews == 11224


def test_rating_source_text():
    from market_researcher.report import rating_source_text

    assert rating_source_text(_game()) == "SteamSpy estimate"
    assert rating_source_text(_game(rating_source="steam", steamspy_rating=31)) == "Steam's own numbers"
    assert rating_source_text(_game(rating_source="steam", steamspy_rating=40)) == "Steam's own numbers (SteamSpy says 40%)"
    assert rating_source_text(_game(rating_source="steam", offtopic_reviews=6369)).endswith(
        "; 6,369 reviews from review-bomb periods count toward demand, not % positive")


# --- "is it already fixed?" ------------------------------------------------------------------

def _rated(old: tuple[int, int], new: tuple[int, int], old_months=24) -> list[HistPoint]:
    """old_months of (up, down) per month, then 12 recent months of (up, down)."""
    pts = [old] * old_months + [new] * 12
    n = len(pts)
    return [HistPoint(date=NOW - (n - 1 - i) * MONTH, up=u, down=d) for i, (u, d) in enumerate(pts)]


def test_recent_rating():
    assert risk.recent_rating(_rated((10, 90), (8, 2)), NOW) == 80
    assert risk.recent_rating([], NOW) is None


def test_much_better_lately_is_flagged_and_costs_points():
    from market_researcher import scoring

    flags = risk.check_recovered(_rated((40, 60), (8, 2)), NOW)  # 40% all along, 80% lately
    assert [f.code for f in flags] == ["recovered"]
    assert "80% positive in the last 12 months" in flags[0].message
    g = Game(appid=1, name="x", positive=4000, negative=6000, price_cents=999)
    assert scoring.score(g, flags, None).penalty == 20


def test_steady_or_thin_recent_rating_is_not_flagged():
    assert risk.check_recovered(_rated((40, 60), (5, 5)), NOW) == []  # 50% lately: +6 points, under 70
    assert risk.check_recovered(_rated((40, 60), (3, 0)), NOW) == []  # 36 recent reviews: too few to judge
    assert risk.check_recovered([], NOW) == []
    assert risk.check_recovered(_rated((77, 23), (77, 23)), NOW) == []  # always liked: nothing to recover from
    # reaching 70%+ lately is enough even when the all-time rating is close
    assert risk.check_recovered(_rated((60, 40), (6, 2)), NOW)[0].code == "recovered"


def test_store_price_fills_steamspy_null_price():
    # SteamSpy sends price null for games it hasn't indexed yet (SHRED A BILLION, Dec 2026): not F2P
    from market_researcher import pipeline
    g = parse_game({"appid": 5472080, "name": "SHRED A BILLION", "price": None, "initialprice": None})
    assert g.base_price == 0
    d = AppDetails(appid=5472080, type="game", name="SHRED A BILLION",
                   price_initial_cents=699, price_final_cents=559, discount_percent=20)
    g = pipeline.store_price(g, d)
    assert (g.base_price, g.price_cents, g.discount) == (6.99, 559, 20)


def test_store_price_keeps_steamspy_without_store_price():
    from market_researcher import pipeline
    g = parse_game({"appid": 1, "name": "X", "price": "999", "initialprice": "999"})
    assert pipeline.store_price(g, None).base_price == 9.99
    assert pipeline.store_price(g, AppDetails(appid=1, type="game", name="X")).base_price == 9.99
    free = AppDetails(appid=1, type="game", name="X", is_free=True)
    assert pipeline.store_price(g, free).base_price == 0


def test_store_tags_fill_steamspy_empty_tags(monkeypatch):
    # SteamSpy sends tags [] for games it hasn't indexed: a new VR game skipped the niche check
    from market_researcher import pipeline

    monkeypatch.setattr(steam_store, "store_tags", lambda http, appid: ["VR", "Simulation"])
    g = pipeline.with_store_tags(None, parse_game({"appid": 1, "name": "X", "tags": []}))
    assert list(g.tags) == ["VR", "Simulation"]
    assert [f.code for f in risk.assess(g, None, [])] .count("niche") == 1
    kept = parse_game({"appid": 1, "name": "X", "tags": {"Indie": 50}})
    assert list(pipeline.with_store_tags(None, kept).tags) == ["Indie"]


def test_store_tags_failure_keeps_game(monkeypatch):
    from market_researcher import pipeline

    def down(http, appid):
        raise RuntimeError("redirected")

    monkeypatch.setattr(steam_store, "store_tags", down)
    assert pipeline.with_store_tags(None, parse_game({"appid": 1, "name": "X"})).tags == {}


def test_parse_item_tag_ids():
    data = {"response": {"store_items": [{"appid": 5, "tagids": [21, 599, 1664]}]}}
    assert steam_store.parse_item_tag_ids(data) == [21, 599, 1664]
    assert steam_store.parse_item_tag_ids({"response": {}}) == []


def test_unindexed_steamspy_rating_and_owners_not_shown(monkeypatch):
    # SHRED A BILLION (Dec 2026): SteamSpy positive 0, negative 0, owners "0 .. 20,000"
    from market_researcher import pipeline
    from market_researcher.report import rating_source_text

    g = parse_game({"appid": 5472080, "name": "SHRED A BILLION", "positive": 0, "negative": 0,
                    "owners": "0 .. 20,000"})
    assert g.owners == ""
    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (2700, 2827, 2827))
    g = pipeline.official_reviews(None, g, [])
    assert g.steamspy_rating is None and "SteamSpy" not in rating_source_text(g)
    assert parse_game({"appid": 1, "name": "X", "positive": 5, "negative": 5,
                       "owners": "0 .. 20,000"}).owners == "0 .. 20,000"


def test_no_review_numbers_anywhere_is_an_error(monkeypatch):
    from market_researcher import pipeline
    from market_researcher.notices import NoReviewNumbers, friendly_error

    def down(http, appid):
        raise RuntimeError("redirected")

    monkeypatch.setattr(steam_store, "review_summary", down)
    with pytest.raises(NoReviewNumbers) as e:
        pipeline.official_reviews(None, _game(positive=0, negative=0), [])
    assert friendly_error(e.value).title == "No review numbers"
    assert pipeline.official_reviews(None, _game(), []).reviews == 1000  # SteamSpy's, as before


def test_game_steamspy_doesnt_know_comes_from_steam(monkeypatch):
    # SteamSpy answers name null for a game it has never seen; the game was dropped without a word
    from market_researcher import pipeline

    monkeypatch.setattr(pipeline.steamspy, "game_details", lambda http, appid: None)
    monkeypatch.setattr(steam_store, "app_details", lambda http, appid: AppDetails(
        appid=appid, type="game", name="Unharvest", price_initial_cents=699, price_final_cents=559))
    monkeypatch.setattr(steam_store, "review_histogram", lambda http, appid: [])
    monkeypatch.setattr(steam_store, "review_summary", lambda http, appid: (15, 19, 19))
    monkeypatch.setattr(pipeline, "review_sample", lambda *a, **kw: [])
    a = pipeline.analyze_game(None, 5138990)
    assert (a.game.name, a.game.reviews, a.game.base_price) == ("Unharvest", 19, 6.99)
    monkeypatch.setattr(steam_store, "app_details", lambda http, appid: None)
    assert pipeline.analyze_game(None, 5138990) is None

# --- regional prices in the revenue estimate (#45) ------------------------------------------------

def _regional(monkeypatch, counts, prices):
    from market_researcher.models import RegionalPrice

    monkeypatch.setattr(steam_store, "language_reviews", lambda http, appid, language: counts.get(language, 0))
    monkeypatch.setattr(steam_store, "regional_price", lambda http, appid, cc: prices[cc] and RegionalPrice(
        country=cc, currency=prices[cc][0], initial_cents=prices[cc][1], final_cents=1))


def _paid(**kw):
    return _game(**{"positive": 900, "negative": 100, "initial_price_cents": 1499, "rating_source": "steam", **kw})


def test_every_language_priced_apart_has_a_vat_rate_and_a_name():
    from market_researcher import config
    from market_researcher.report import LANGUAGE_NAMES

    assert set(config.LANGUAGE_COUNTRIES) == set(config.LANGUAGE_VAT) == set(LANGUAGE_NAMES)


def test_korean_reviews_count_at_the_korean_price(monkeypatch):  # Disaster Band: 26% Korean (#50)
    from market_researcher import pipeline
    from market_researcher.report import price_basis

    _regional(monkeypatch, {"koreana": 300}, {"kr": ("USD", 500)})
    g = pipeline.with_language_prices(None, _paid())
    assert [(p.language, p.share, p.usd) for p in g.language_prices] == [("koreana", 0.3, 5.0)]
    assert "30% of reviews in Korean: $5.00" in price_basis(g)


def test_revenue_uses_regional_prices_by_review_language(monkeypatch):
    # Anomaly President (Dec 2026): 82% Turkish reviews at $6.99, estimated at the US $14.99
    from market_researcher import pipeline
    from market_researcher.report import price_basis

    monkeypatch.setattr(pipeline.exchange, "usd_rates", lambda http: ({"CNY": 6.0}, ""))
    _regional(monkeypatch, {"turkish": 800, "schinese": 100, "russian": 19}, {"tr": ("USD", 699), "cn": ("CNY", 4800)})
    g = pipeline.with_language_prices(None, _paid())  # 1.9% Russian: no price request (prices has no "ru")
    assert [(p.language, p.share, p.usd) for p in g.language_prices] == [("turkish", 0.8, 6.99), ("schinese", 0.1, 8.0)]
    assert g.box_price == pytest.approx(0.8 * 6.99 + 0.1 * 8 + 0.1 * 14.99) and g.base_price == 14.99
    assert price_basis(g) == ("Revenue uses an average price of $7.89 (80% of reviews in Turkish: $6.99, "
                              "10% of reviews in Simplified Chinese: $8.00; the rest: US price $14.99)")


def test_revenue_keeps_the_us_price_without_regional_data(monkeypatch):
    from market_researcher import pipeline
    from market_researcher.report import price_basis

    _regional(monkeypatch, {"turkish": 800}, {"tr": None})  # not sold there
    g = pipeline.with_language_prices(None, _paid())
    assert g.box_price == 14.99 and price_basis(g) == ""
    _regional(monkeypatch, {"schinese": 800}, {"cn": ("CNY", 4800)})
    monkeypatch.setattr(pipeline.exchange, "usd_rates", lambda http: ({}, ""))  # no rate for the currency
    assert pipeline.with_language_prices(None, _paid()).box_price == 14.99

    def down(*a):
        raise RuntimeError("redirected")

    monkeypatch.setattr(steam_store, "language_reviews", down)
    assert pipeline.with_language_prices(None, _paid()).box_price == 14.99
    # Not even asked: free games, and games whose review total isn't Steam's own
    monkeypatch.setattr(steam_store, "language_reviews", lambda *a: pytest.fail("asked"))
    pipeline.with_language_prices(None, _paid(initial_price_cents=0))
    pipeline.with_language_prices(None, _paid(rating_source="histogram"))
