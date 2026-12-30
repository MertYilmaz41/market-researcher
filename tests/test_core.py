import pytest

from market_researcher import boxmethod
from market_researcher.discover import filter_candidates, parse_rating_range
from market_researcher.sources.steamspy import parse_game

SAMPLE = {
    "1": {"appid": 1, "name": "Great Game", "positive": 900, "negative": 100, "price": "999", "initialprice": "999"},
    "2": {"appid": 2, "name": "Underserved Sim", "positive": 300, "negative": 300, "price": "499", "initialprice": "1999", "discount": "75"},
    "3": {"appid": 3, "name": "Tiny Game", "positive": 10, "negative": 40, "price": "0", "initialprice": "0"},
    "4": {"appid": 4, "name": "Awful Game", "positive": 20, "negative": 480, "price": "", "initialprice": None},
}


def test_box_method_guide_examples():
    # Guide: 100 reviews x 45 = 4,500 units -> $45k at $10; 900 reviews -> $405k
    assert boxmethod.estimate(100, 10).units_mid == 4_500
    assert boxmethod.estimate(100, 10).gross_mid == 45_000
    assert boxmethod.estimate(900, 10).gross_mid == 405_000
    est = boxmethod.estimate(100, 10)
    assert (est.gross_low, est.gross_high) == (30_000, 100_000)


def test_after_steam_takes_off_vat_refunds_and_steams_share():
    from market_researcher.models import Game, LanguagePrice

    g = Game(appid=1, name="G", positive=90, negative=10, initial_price_cents=1000)
    # 8.5% tax, 10% refunds, 30% to Steam
    assert boxmethod.after_steam(g) == pytest.approx(tuple(n * 10 * 0.915 * 0.9 * 0.7 for n in (3000, 4500, 10000)))
    g.language_prices = [LanguagePrice(language="turkish", share=0.5, usd=6), LanguagePrice(language="brazilian", share=0.5, usd=5)]
    assert boxmethod.after_steam(g)[1] == pytest.approx(4500 * (0.5 * 5 + 0.5 * 5) * 0.9 * 0.7)  # $6 is $5 + 20% VAT; Brazil has none
    # Above $10M Steam takes 25%, above $50M 20%, each on its own part
    g = Game(appid=1, name="G", positive=1_000_000, negative=0, initial_price_cents=1000)
    revenue = 45_000_000 * 10 * 0.915 * 0.9
    assert boxmethod.after_steam(g)[1] == pytest.approx(7e6 + 30e6 + (revenue - 50e6) * 0.8)
    assert boxmethod.after_steam(Game(appid=1, name="Free", positive=5, negative=0)) == (0, 0, 0)


def test_parse_and_filter():
    games = [parse_game(row) for row in SAMPLE.values()]
    assert len(games) == 4
    sim = next(g for g in games if g.appid == 2)
    assert sim.reviews == 600 and sim.rating == 50.0 and sim.base_price == 19.99

    hits = filter_candidates(games, min_reviews=100, min_rating=5, max_rating=70)
    # Great Game (90%) too positive, Tiny Game too few reviews, Awful Game 4% < 5%
    assert [g.appid for g in hits] == [2]


def test_filter_sorted_by_rating_ascending():
    games = [parse_game(row) for row in SAMPLE.values()]
    hits = filter_candidates(games, min_reviews=1, min_rating=0, max_rating=100)
    assert [round(g.rating) for g in hits] == sorted(round(g.rating) for g in hits)


def test_parse_rating_range():
    assert parse_rating_range("5-70") == (5.0, 70.0)


@pytest.mark.parametrize("bad", ["70", "a-b", "70-5", "-5-70", "5-101", ""])
def test_parse_rating_range_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        parse_rating_range(bad)


@pytest.mark.parametrize("args, opens_ui", [
    ([], True),                          # `market-researcher` alone opens the web UI
    (["--lang", "tr"], True),            # options without a command too
    (["--help"], False),
    (["discover", "--tag", "Job Simulator"], False),
    (["ui", "--port", "9000"], False),   # already has a command: not added twice
])
def test_start_opens_ui_without_a_command(monkeypatch, args, opens_ui):
    import sys

    import typer

    from market_researcher import cli

    monkeypatch.setattr("sys.argv", ["market-researcher", *args])
    seen = []
    monkeypatch.setattr(typer.Typer, "__call__", lambda self: seen.append(sys.argv[1:]))
    cli.start()
    assert seen == [[*args, "ui"] if opens_ui else args]
