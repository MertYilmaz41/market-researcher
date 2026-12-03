"""Steam store search: the games of a search's tags (pipeline.tag_games).

The endpoint returns JSON with the result rows as HTML. Each row has the appid, title, review summary
("78% of the 3,325 user reviews") and price in cents, which is all steps 1-3 need. Several tag ids in one
query return only games with all of them. Sorted by review score, the results leave out games without one
(under 10 reviews), which saves most pages; it can't sort by review count, so they're read page by page.
Review counts are English reviews only (Steam computes the row's score in the visitor's language);
analyze_game loads Steam's all-language numbers later.
SteamSpy's tag lists were far smaller than Steam's (Colony Sim: 34 of 472 games with 100+ reviews, Nov 2026;
docs/measurements.md).

Every rated game at once (the score, Markets) comes from Steam's store query API instead: 1,000 games per request.
"""

import datetime as dt
import html
import json
import re
from collections.abc import Callable

from .. import config
from ..http import HttpClient
from ..models import Game

SEARCH_URL = "https://store.steampowered.com/search/results/"
PAGE_SIZE = 100
QUERY_URL = "https://api.steampowered.com/IStoreQueryService/Query/v1/"  # no key needed
QUERY_SIZE = 1000
SORT_APPID = 2  # the other orders change between requests, which repeats some games and misses others
HIDDEN_CONTENT = {3, 4}  # adult-only sexual content, frequent nudity: the store search leaves these out
RATED_REVIEWS = 10  # games with fewer have no review score

_ROW = re.compile(r'<a href="https://store\.steampowered\.com/(?:app|sub|bundle)/')
_APPID = re.compile(r'data-ds-appid="(\d+)"')  # bundles/packages have none or "1,2,3": skipped
_TITLE = re.compile(r'<span class="title">(.*?)</span>', re.S)
_REVIEWS = re.compile(r"(\d+)% of the ([\d,]+) user reviews")
_FINAL = re.compile(r'data-price-final="(\d+)"')
_ORIGINAL = re.compile(r'class="discount_original_price">[^\d<]*([\d,]+)\.(\d\d)')
_TAG_IDS = re.compile(r'data-ds-tagids="\[([\d,]*)\]"')  # the game's first 7 tags
_RELEASED = re.compile(r'search_released[^>]*>\s*([^<]*?)\s*<')


def parse_date(text: str) -> dt.date | None:
    """"Aug 17, 2026", "17 Aug, 2026" or "Aug 2026" (the 1st); None for "Coming soon" and the like."""
    for fmt in ("%b %d, %Y", "%d %b, %Y", "%b %Y"):
        try:
            return dt.datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            continue
    return None


def parse_search_page(data: dict) -> tuple[list[Game], int]:
    """(games on this page, total results for the query). Pure, for tests."""
    data = data or {}
    games = []
    for row in _ROW.split(data.get("results_html") or "")[1:]:
        appid, title = _APPID.search(row), _TITLE.search(row)
        if not appid or not title:
            continue
        reviews = _REVIEWS.search(html.unescape(row))
        pct, n = (int(reviews[1]), int(reviews[2].replace(",", ""))) if reviews else (0, 0)
        positive = round(pct * n / 100)
        final, original, released = _FINAL.search(row), _ORIGINAL.search(row), _RELEASED.search(row)
        tag_ids = _TAG_IDS.search(row)
        price = int(final[1]) if final else 0
        games.append(Game(
            appid=int(appid[1]),
            name=html.unescape(title[1]).strip(),
            positive=positive,
            negative=n - positive,
            price_cents=price,
            initial_price_cents=int(original[1].replace(",", "") + original[2]) if original else price,
            release_date=parse_date(released[1]) if released else None,
            tag_ids=[int(t) for t in tag_ids[1].split(",") if t] if tag_ids else [],
        ))
    return games, int(data.get("total_count") or 0)


def parse_query(items: list[dict]) -> list[Game]:
    """The store query's rated games, with the numbers the search rows have. Pure, for tests."""
    games = []
    for i in items:
        reviews = i.get("reviews") or {}
        # English reviews where Steam splits them by language, as in the search
        summary = reviews.get("summary_language_specific") or reviews.get("summary_filtered") or {}
        n = summary.get("review_count", 0)
        if n < RATED_REVIEWS or HIDDEN_CONTENT & set(i.get("content_descriptorids", [])):
            continue
        positive = round(summary.get("percent_positive", 0) * n / 100)
        option, released = i.get("best_purchase_option") or {}, (i.get("release") or {}).get("steam_release_date")
        price = int(option.get("final_price_in_cents", 0))
        games.append(Game(
            appid=i["appid"],
            name=i.get("name", ""),
            positive=positive,
            negative=n - positive,
            price_cents=price,
            initial_price_cents=int(option.get("original_price_in_cents", price)),
            release_date=dt.datetime.fromtimestamp(released, dt.timezone.utc).date() if released else None,
            tag_ids=i.get("tagids", [])[:7],
        ))
    return games


def rated_games(http: HttpClient, on_page: Callable[[int, int], None] | None = None) -> list[Game]:
    """Every rated game on Steam, through the store query."""
    games, start, total = {}, 0, None
    while total is None or start < total:
        query = {
            "query": {"start": start, "count": QUERY_SIZE, "sort": SORT_APPID,
                      "filters": {"released_only": True, "type_filters": {"include_games": True}}},
            "context": {"language": "english", "country_code": "US"},
            "data_request": {"include_reviews": True, "include_release": True, "include_tag_count": 7},
        }
        data = http.get_json(QUERY_URL, {"input_json": json.dumps(query)}, ttl=config.TTL_TAG_SEARCH)["response"]
        total = data["metadata"]["total_matching_records"]
        games.update((g.appid, g) for g in parse_query(data.get("store_items", [])))
        start += QUERY_SIZE
        if on_page:
            on_page(start // QUERY_SIZE, -(-total // QUERY_SIZE))
    return list(games.values())


def games_by_tags(http: HttpClient, tag_ids: list[int],
                  on_page: Callable[[int, int], None] | None = None) -> list[Game]:
    """Every game with a review score and all of these Steam tag ids (none: every rated game on Steam).
    on_page(pages done, total pages)."""
    if not tag_ids:
        return rated_games(http, on_page)
    games, start, total = [], 0, None
    while total is None or start < total:
        params = {"query": "", "start": start, "count": PAGE_SIZE, "category1": 998, "sort_by": "Reviews_DESC",
                  "infinite": 1, "cc": "us", "l": "english", "tags": ",".join(map(str, tag_ids))}
        page, total = parse_search_page(http.get_json(SEARCH_URL, params, ttl=config.TTL_TAG_SEARCH))
        if not page:  # past the end, or the markup changed
            break
        games.extend(page)
        start += PAGE_SIZE
        if on_page:
            on_page(start // PAGE_SIZE, -(-total // PAGE_SIZE))
    seen = set()  # a game can move between pages while we read them
    return [g for g in games if not (g.appid in seen or seen.add(g.appid))]
