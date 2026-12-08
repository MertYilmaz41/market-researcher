import pytest

from market_researcher import risk
from market_researcher.mining import mine
from market_researcher.mining.keywords import _hits, clean, core_phrases


def rev(text, up=False, votes=0, i=[0]):
    from market_researcher.models import Review

    i[0] += 1
    return Review(recommendation_id=str(i[0]), text=text, voted_up=up, votes_up=votes)


def codes(result):
    return {c.code: c.count for c in result.categories}


def test_categories_detected():
    neg = [
        rev("The controls are clunky and the camera is awful."),
        rev("So buggy. It crashed twice and I lost my progress."),
        rev("Confusing menus, no explanation of anything."),
        rev("Gets repetitive fast, nothing to do after 2 hours."),
        rev("Terrible performance, constant stutter."),
        rev("Devs abandoned it, no updates for years."),
        rev("This is nowhere near a simulator, totally arcadey."),
    ]
    got = codes(mine(neg, []))
    for code in ["controls", "bugs", "ui_ux", "content", "performance", "abandoned", "realism"]:
        assert got.get(code, 0) >= 1, code


def test_negated_bugs_not_counted():
    got = codes(mine([rev("Not buggy at all, never crashed, but it is boring.")], []))
    assert "bugs" not in got and got["content"] == 1


def test_hardly_any_bugs_not_counted():
    # a real quote that was shown as a bug complaint
    text = "to start of positive... the game ran fine and hardly any bugs. But the story is boring."
    assert "bugs" not in codes(mine([rev(text)], []))
    # "barely" alone stays a complaint word: "barely playable, so many bugs"
    assert codes(mine([rev("barely playable, so many bugs")], []))["bugs"] == 1


@pytest.mark.parametrize("text, counted", [
    ("it feels like they fixed a lot of the bugs from the original, and the gameplay is smoother", False),
    ("update: they fixed the bugs. the game is actually fine now", False),
    ("they've fixed most bugs", False),
    ("the latest patch fixed many old bugs", False),
    ("although they fixed a handful of bugs, there are twice as many new bugs", True),  # the second one counts
    ("if they fixed the overworld mission bugs i would", True),
    ("instead of fixing bugs they added dlc", True),
    ("when they have fixed all the bugs and optimized the fps", True),
    ("by the time devs fixed the bugs, you are so fed up", True),
    ("even the promise of the fixed bugs was a lie", True),
    ("they fixed none of the bugs", True),
    ("nothing fixed the issue. sometimes it crashes the game", True),
    ("3 years and you still haven't fixed this career mode getting stuck on loading", True),
    ("the devs should have fixed the bugs before release", True),
    ("i hope they fixed the crashes", True),
    # #10: a negated fix is still a complaint; a negated bug isn't
    ("devs never fixed bugs or major issues", True),
    ("they did not fix the bug where you cannot close the pot", True),
    ("abandoned game, so no fixes to bugs, don't buy it", True),
    ("by not patching significant bugs that make the game nearly unplayable", True),
    ("never had any bugs", False),
    ("no bugs, but boring", False),
    # #11: a wider gap only before "a single / any / even one"
    ("never had a single bug", False),
    ("i haven't come across any bugs like some have", False),
    ("i have never seen so many bugs in a game", True),
    ("not to mention the crashes", True),
    ("didn't see any major crashes, but the game has more bugs than i can count", True),  # the second one counts
])
def test_fixed_bugs_are_not_a_complaint(text, counted):
    """#9: a fix reported as done isn't a bug complaint; conditions, denials and "fixing" still are."""
    assert ("bugs" in _hits(clean(text))) is counted


@pytest.mark.parametrize("text, counted", [
    ("you're headquartered out of a spooky, but seemingly abandoned, ruin", False),
    ("the variety of ideas packed into its abandoned school setting", False),
    ("can't disassemble abandoned structures or place your soldier inside", False),
    ("old buildings and abandoned train tracks", False),
    ("this game has been abandoned", True),
    ("abandoned by the devs", True),
    ("they abandoned the base game for a sequel", True),
    ("the devs have abandoned ship", True),
    ("an abandoned buggy and unfinished mess", True),
    ("it's abandonware", True),
])
def test_abandoned_places_are_not_an_abandoned_game(text, counted):
    """#23: a place left empty in the game world isn't a game its developers left."""
    assert ("abandoned" in _hits(clean(text))) is counted


def test_negation_does_not_hide_content_complaint():
    # "not enough content" IS a complaint even though it contains "not"
    assert codes(mine([rev("There is not enough content here.")], []))["content"] == 1


def test_category_counted_once_per_review():
    assert codes(mine([rev("bug bug bug, crash, glitch, broken")], []))["bugs"] == 1


def test_quote_contains_match_and_prefers_helpful():
    long = "word " * 80 + "the game is buggy beyond belief " + "word " * 80
    m = mine([rev("buggy mess everywhere here", votes=1), rev(long, votes=50)], [])
    bugs = next(c for c in m.categories if c.code == "bugs")
    assert "buggy" in bugs.quotes[0] and len(bugs.quotes[0]) <= 230  # helpful review first, windowed


def test_idea_praise_and_fixability():
    neg = [rev("Great concept but buggy."), rev("Had so much potential."), rev("Just bad, like GTA but worse.")]
    m = mine(neg, [])
    assert round(m.idea_praise_share, 2) == 0.67
    assert 0 < m.fixability < 1  # scope complaint is not fixable


def test_scope_flag_threshold():
    neg = [rev("Wanted GTA in a bus.")] + [rev("boring")] * 4
    assert risk.check_scope(mine(neg, []))[0].code == "scope_unrealistic"
    neg = [rev("Wanted GTA in a bus.")] + [rev("boring")] * 20
    assert risk.check_scope(mine(neg, [])) == []


def test_clean_strips_bbcode_and_urls():
    assert clean("[b]Hi[/b] https://youtube.com/x").split() == ["hi"]


def test_core_phrases_skip_generic():
    pos = ["I love the power washer, great game"] * 5 + ["power washer is fun"] * 3
    phrases = dict(core_phrases(pos))
    assert phrases.get("power washer") == 8
    assert "great game" not in phrases


def test_liked_capture():
    pos = ["I loved the duck hunting. Cool"] * 3
    assert mine([], [rev(t, up=True) for t in pos]).liked[0] == ("duck hunting", 3)


# --- review sample: playtime weights, recent complaints ----------------------------------------

def timed(text, playtime=0, timestamp=0, i=[1000]):
    from market_researcher.models import Review

    i[0] += 1
    return Review(recommendation_id=str(i[0]), text=text, voted_up=False, playtime_minutes=playtime, timestamp=timestamp)


def test_short_playtime_reviews_count_half():
    # one bug review after 10 minutes, one boring review after 50 hours
    m = mine([timed("It crashed.", playtime=10), timed("So boring.", playtime=3000)], [])
    share = {c.code: c.share for c in m.categories}
    assert share["bugs"] == pytest.approx(0.5 / 1.5) and share["content"] == pytest.approx(1 / 1.5)
    assert [c.code for c in m.categories] == ["content", "bugs"]  # sorted by weighted share
    assert {c.code: c.count for c in m.categories} == {"content": 1, "bugs": 1}  # counts stay raw


def test_recent_share_and_trend():
    now = 2_000_000_000
    old, new = now - 3 * 365 * 86400, now - 30 * 86400
    neg = ([timed("Crashes all the time.", timestamp=old)] * 10
           + [timed("Boring and repetitive.", timestamp=new)] * 10)
    m = mine(neg, [], now=now)
    by = {c.code: c for c in m.categories}
    assert m.n_recent_negative == 10
    assert by["bugs"].recent_share == 0 and by["bugs"].trend == "rarely mentioned lately"
    assert by["content"].recent_share == 1 and by["content"].trend == "still common lately"


def test_no_trend_with_few_recent_reviews():
    m = mine([timed("buggy", timestamp=0)] * 20 + [timed("buggy", timestamp=2_000_000_000)] * 3, [], now=2_000_000_000)
    assert m.categories[0].recent_share is None and m.categories[0].trend == ""


def test_price_and_cheater_complaints():
    got = codes(mine([rev("Not worth the money, pay to win and full of microtransactions."),
                      rev("Servers are full of cheaters and hackers."),
                      rev("No cheaters so far, and not overpriced. But it is boring.")], []))
    assert got["price"] == 1 and got["cheaters"] == 1
    # a single-player cheat menu, or a complaint about anti-cheat software, is not about cheaters
    assert "cheaters" not in codes(mine([rev("Added kernel-level anti-cheat and the cheat menu is gone.")], []))
    # paywalls, DLC and real-money purchases; a game merely bought on sale or a cash-grab is not
    for text in ("Half the classes are locked behind a DLC.", "You have to pay real money for every gun.",
                 "Only get it on a big sale.", "A monthly subscription for an old game."):
        assert "price" in codes(mine([rev(text)], [])), text
    for text in ("I bought it on sale and the controls are awful.", "Just a money grab by lazy devs."):
        assert "price" not in codes(mine([rev(text)], [])), text


def test_price_and_cheaters_are_scored_only_on_schema_2_rows():
    from market_researcher.mining import evaluate as ev
    rows = [{"text": "Not worth the money.", "labels": []},  # labeled before price was a category
            {"text": "Not worth the money.", "labels": ["price"], "schema": 2},
            {"text": "Full of cheaters.", "labels": [], "schema": 2}]
    scores, _ = ev.evaluate(rows)
    assert (scores["price"].tp, scores["price"].fp) == (1, 0)
    assert scores["cheaters"].fp == 1
