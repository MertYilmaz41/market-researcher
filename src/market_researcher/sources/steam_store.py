"""Steam store endpoints: appdetails, review histogram, review texts, tag catalog."""

import json
from collections.abc import Callable

from .. import config
from ..http import HttpClient
from ..models import AppDetails, HistPoint, RegionalPrice, Review

STORE = "https://store.steampowered.com"


def parse_app_details(appid: int, data: dict) -> AppDetails | None:
    entry = data.get(str(appid)) or {}
    if not entry.get("success"):
        return None  # delisted, region-locked or unknown appid
    d = entry["data"]
    price = d.get("price_overview") or {}
    cats = d.get("categories") or []
    release = d.get("release_date") or {}
    return AppDetails(
        appid=appid,
        type=d.get("type", ""),
        name=d.get("name", ""),
        is_free=bool(d.get("is_free")),
        price_initial_cents=price.get("initial", 0),
        price_final_cents=price.get("final", 0),
        discount_percent=price.get("discount_percent", 0),
        category_ids=[c["id"] for c in cats],
        categories=[c["description"] for c in cats],
        release_date=release.get("date", ""),
        coming_soon=bool(release.get("coming_soon")),
    )


def app_details(http: HttpClient, appid: int) -> AppDetails | None:
    data = http.get_json(
        f"{STORE}/api/appdetails",
        {"appids": appid, "cc": "us", "l": "english"},
        ttl=config.TTL_STORE_DETAILS,
    )
    return parse_app_details(appid, data or {})


def parse_price(appid: int, country: str, data: dict) -> RegionalPrice | None:
    """None if the game isn't sold there (unknown, region-locked) or is free (data is then an empty list)."""
    entry = data.get(str(appid)) or {}
    d = entry.get("data") if entry.get("success") else None
    price = d.get("price_overview") if isinstance(d, dict) else None
    if not price:
        return None
    return RegionalPrice(
        country=country,
        currency=price.get("currency", ""),
        initial_cents=price.get("initial", 0),
        final_cents=price.get("final", 0),
        discount_percent=price.get("discount_percent", 0),
        # initial_formatted is empty without a discount; the table compares undiscounted prices
        text=price.get("initial_formatted") or price.get("final_formatted", ""),
    )


def regional_price(http: HttpClient, appid: int, country: str) -> RegionalPrice | None:
    data = http.get_json(
        f"{STORE}/api/appdetails",
        {"appids": appid, "cc": country, "filters": "price_overview"},
        ttl=config.TTL_STORE_DETAILS,
    )
    return parse_price(appid, country, data or {})


def parse_histogram(data: dict) -> list[HistPoint]:
    rollups = (data.get("results") or {}).get("rollups") or []
    return [
        HistPoint(date=r["date"], up=r["recommendations_up"], down=r["recommendations_down"])
        for r in rollups
    ]


def review_histogram(http: HttpClient, appid: int, ttl: float = config.TTL_HISTOGRAM) -> list[HistPoint]:
    data = http.get_json(
        f"{STORE}/appreviewhistogram/{appid}",
        {"l": "english", "review_score_preference": 0},
        ttl=ttl,
    )
    return parse_histogram(data or {})


REVIEWS_API = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"
# store.steampowered.com/appreviews was retired in Oct 2026 (redirects to the homepage).
# Its replacement takes protobuf-style params in `input_json`; review_type is numeric.
REVIEW_TYPES = {"all": 0, "positive": 1, "negative": 2}
# `filter` is numeric too: strings ("recent") are silently ignored and give most-helpful order.
REVIEW_ORDERS = {"all": 0, "recent": 1}  # 0 = most helpful first, 1 = newest first


def parse_reviews(data: dict) -> list[Review]:
    return [
        Review(
            recommendation_id=str(r.get("recommendationid", "")),
            text=r.get("review", ""),
            voted_up=bool(r.get("voted_up")),
            votes_up=r.get("votes_up", 0),
            # playtime when the review was written; total playtime only if that's missing
            playtime_minutes=(r.get("author") or {}).get("playtime_at_review")
            or (r.get("author") or {}).get("playtime_forever", 0),
            timestamp=r.get("timestamp_created", 0),
        )
        for r in data.get("reviews") or []
    ]


def reviews(
    http: HttpClient,
    appid: int,
    review_type: str = "negative",  # "negative" | "positive" | "all"
    limit: int = 300,
    language: str = "english",
    order: str = "all",  # "all" = most helpful first, "recent" = newest first
    on_page: Callable[[int], None] | None = None,
) -> list[Review]:
    """Page through review texts (all time) until `limit` is reached. on_page(n) gets the count so far
    after each page (the web UI shows it; one of Steam's review pages can take a minute)."""
    out: list[Review] = []
    cursor = "*"
    while len(out) < limit:
        query = {
            "appid": appid,
            "filter": REVIEW_ORDERS[order],
            "day_range": 0,  # 0 = all time; the default is only the last 30 days
            "review_type": REVIEW_TYPES[review_type],
            "language": language,
            "purchase_type": "all",
            "num_per_page": min(100, limit - len(out)),
            "cursor": cursor,
        }
        data = http.get_json(
            REVIEWS_API, {"input_json": json.dumps(query, sort_keys=True)}, ttl=config.TTL_REVIEWS
        )
        resp = (data or {}).get("response") or {}
        page = parse_reviews(resp)
        out.extend(page)
        if on_page:
            on_page(min(len(out), limit))
        next_cursor = resp.get("cursor")
        if not page or not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    return out[:limit]


def parse_review_summary(data: dict) -> tuple[int, int] | None:
    """(positive, total) from GetAppReviews' query_summary; None if missing or empty."""
    s = ((data or {}).get("response") or {}).get("query_summary") or {}
    total = s.get("total_reviews") or 0
    return (s.get("total_positive", 0), total) if total else None


def _review_counts(http: HttpClient, appid: int, language: str = "all", **extra) -> tuple[int, int] | None:
    query = {"appid": appid, "languages": [language], "review_type": 0, "filter": 0, "day_range": 0,
             "purchase_type": "all", "num_per_page": 0, "cursor": "*", **extra}
    data = http.get_json(REVIEWS_API, {"input_json": json.dumps(query, sort_keys=True)}, ttl=config.TTL_HISTOGRAM)
    return parse_review_summary(data or {})


def language_reviews(http: HttpClient, appid: int, language: str) -> int:
    """How many of the game's reviews are written in the language (Steam's code, e.g. "turkish")."""
    counts = _review_counts(http, appid, language)
    return counts[1] if counts else 0


def review_summary(http: HttpClient, appid: int) -> tuple[int, int, int] | None:
    """Steam's own numbers: (positive, total, total including off-topic periods).

    positive/total are the store page's "All Reviews" number (all languages), which leaves out
    off-topic review-bomb periods that Steam confirmed. The third count includes them: those
    reviewers mostly bought the game, so they still show demand. Without `languages: ["all"]` the
    summary is English-only, whatever `language` says."""
    rated = _review_counts(http, appid)
    if rated is None:
        return None
    everything = _review_counts(http, appid, filter_offtopic_activity=0)
    return (*rated, max(rated[1], everything[1] if everything else 0))


TAGS_API = "https://api.steampowered.com/IStoreService/GetTagList/v1/"


def parse_tag_ids(data: dict) -> dict[str, int]:
    """Steam tag name -> tag id."""
    tags = ((data or {}).get("response") or {}).get("tags") or []
    return {t["name"].strip(): t["tagid"] for t in tags if (t.get("name") or "").strip() and t.get("tagid")}


def parse_tag_list(data: dict) -> list[str]:
    tags = ((data or {}).get("response") or {}).get("tags") or []
    names = {t["name"].strip() for t in tags if (t.get("name") or "").strip()}
    return sorted(names, key=str.casefold)


def _tag_catalog(http: HttpClient) -> dict:
    return http.get_json(TAGS_API, {"language": "english"}, ttl=config.TTL_TAG_NAMES)


def tag_names(http: HttpClient) -> list[str]:
    """All Steam user tags (about 450), A-Z. pipeline.tag_games finds their games on SteamSpy, or via
    Steam's store search for the tags SteamSpy can't search."""
    return parse_tag_list(_tag_catalog(http))


def tag_ids(http: HttpClient) -> dict[str, int]:
    return parse_tag_ids(_tag_catalog(http))


ITEMS_API = "https://api.steampowered.com/IStoreBrowseService/GetItems/v1/"  # no key needed


def parse_item_tag_ids(data: dict) -> list[int]:
    """The tag ids of the first store item, most voted first (the store query's StoreItem shape)."""
    items = ((data or {}).get("response") or {}).get("store_items") or []
    return list(items[0].get("tagids") or []) if items else []


def store_tags(http: HttpClient, appid: int) -> list[str]:
    """The game's store tags by Steam's names, most voted first. For games SteamSpy hasn't indexed (it sends
    tags [] for them, so the niche and hard-tech checks would pass without looking)."""
    query = {"ids": [{"appid": appid}], "context": {"language": "english", "country_code": "US"},
             "data_request": {"include_tag_count": 20}}
    data = http.get_json(ITEMS_API, {"input_json": json.dumps(query)}, ttl=config.TTL_STORE_DETAILS)
    names = {i: n for n, i in tag_ids(http).items()}
    return [names[t] for t in parse_item_tag_ids(data) if t in names]
