"""Live checks of every outside endpoint the app reads: do they still answer, in the shape we parse?

    MR_LIVE=1 uv run pytest tests/test_live.py -v

Skipped unless MR_LIVE=1, so the normal test run never touches the network. CI runs them weekly
(.github/workflows/live.yml), so a Steam or SteamSpy change shows up as a failed run (and an email)
before users see empty or wrong results. Each test checks one endpoint, so a failure names it.
Uses a throwaway cache: nothing comes from, or goes into, the user's cache.
"""

import os
import time

import pytest

from market_researcher.cache import Cache
from market_researcher.http import HttpClient
from market_researcher.models import Game
from market_researcher.sources import exchange, steam_search, steam_store, steamspy
from market_researcher.sources.steam_store import language_reviews, store_tags  # the real ones: conftest fakes them for other tests

pytestmark = pytest.mark.skipif(os.environ.get("MR_LIVE") != "1", reason="live network checks: set MR_LIVE=1")

STARDEW = 413150  # big, priced, steadily reviewed: its numbers barely move
DAY = 24 * 3600


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    return HttpClient(cache=Cache(tmp_path_factory.mktemp("live") / "cache.sqlite"), use_cache=False)


def test_steamspy_game_details(http):
    game = steamspy.game_details(http, STARDEW)
    assert game is not None and game.positive > 100_000
    assert len(game.tags) >= 10


def test_steam_appdetails(http):
    details = steam_store.app_details(http, STARDEW)
    assert details is not None and details.type == "game"
    assert details.price_initial_cents > 0 and details.release_date


def test_regional_price(http):
    jp = steam_store.regional_price(http, STARDEW, "jp")
    assert jp is not None and jp.currency == "JPY" and jp.initial_cents > 0 and jp.text
    assert steam_store.regional_price(http, 570, "us") is None  # Dota 2 is free: no price


def test_exchange_rates(http):
    rates, date = exchange.usd_rates(http)
    assert rates["USD"] == 1 and 50 < rates["JPY"] < 500 and date


def test_review_histogram(http):
    hist = steam_store.review_histogram(http, STARDEW)
    assert len(hist) >= 100  # monthly since 2016
    assert time.time() - hist[-1].date < 62 * DAY  # reaches the current month
    assert sum(p.total for p in hist) > 100_000


def test_review_texts_negative_and_newest(http):
    negative = steam_store.reviews(http, STARDEW, "negative", limit=5)
    assert len(negative) == 5 and not any(r.voted_up for r in negative)
    assert all(r.text and r.timestamp and r.recommendation_id for r in negative)
    newest = steam_store.reviews(http, STARDEW, "all", limit=5, order="recent")
    assert time.time() - newest[0].timestamp < 30 * DAY  # numeric filter=1 still means newest first


def test_review_summary(http):
    summary = steam_store.review_summary(http, STARDEW)
    assert summary is not None
    positive, total, with_offtopic = summary
    assert total > 100_000 and 0.9 < positive / total <= 1 and with_offtopic >= total


def test_language_reviews(http):
    total = steam_store.review_summary(http, STARDEW)[1]
    assert 0.01 < language_reviews(http, STARDEW, "turkish") / total < 0.5  # an unknown code would answer 0


def test_store_tags(http):
    tags = store_tags(http, STARDEW)
    assert len(tags) >= 10 and "Farming Sim" in tags[:5]


def test_tag_catalog(http):
    names = steam_store.tag_names(http)
    assert len(names) >= 400 and "Colony Sim" in names
    assert steam_store.tag_ids(http)["Incremental"] > 0


def test_store_search_page(http):
    tag_id = steam_store.tag_ids(http)["Incremental"]
    params = {"query": "", "start": 0, "count": steam_search.PAGE_SIZE, "tags": tag_id, "category1": 998,
              "infinite": 1, "cc": "us", "l": "english"}
    games, total = steam_search.parse_search_page(http.get_json(steam_search.SEARCH_URL, params))
    assert total > 1000
    assert len(games) >= 50  # most rows parse: the markup still matches
    assert sum(g.positive + g.negative > 0 for g in games) >= 25
    assert any(g.price_cents > 0 for g in games)
    assert all(isinstance(g, Game) and g.name for g in games)


def test_store_query(http):
    """The first page of every rated game (the oldest appids)."""
    class OnePage:
        def get_json(self, *args, **kwargs):
            data = http.get_json(*args, **kwargs)
            assert data["response"]["metadata"]["total_matching_records"] > 100_000
            data["response"]["metadata"]["total_matching_records"] = 1
            return data

    games = steam_search.rated_games(OnePage())
    assert len(games) >= 300
    assert any(g.name == "Portal" and g.reviews > 10_000 and g.price_cents and g.tag_ids and g.release_date
               for g in games)


def test_store_search_by_several_tags(http):
    """Several tags in one query: only games with all of them, and only games with a review score."""
    ids = steam_store.tag_ids(http)
    games = steam_search.games_by_tags(http, [ids["Deckbuilding"], ids["Pinball"]])
    assert 5 <= len(games) <= 2000 and any(g.name == "Peglin" for g in games)
    assert all(g.reviews >= 10 for g in games)


