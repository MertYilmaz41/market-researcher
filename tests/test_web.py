import time

import pytest
from fastapi.testclient import TestClient

from market_researcher import boxmethod, notices, pipeline
from market_researcher.cache import Cache
from market_researcher.http import HttpClient
from market_researcher.models import HistPoint, OpportunitySummary
from market_researcher.pipeline import TagResult
from market_researcher.runs import RunStore
from market_researcher.web import server
from market_researcher.web.server import app

from test_m4 import analysis, flag


@pytest.fixture(autouse=True)
def run_store(tmp_path, monkeypatch):
    """Saved runs go to a temp DB, never the user's real one; jobs start from scratch."""
    store = RunStore(tmp_path / "runs.sqlite")
    monkeypatch.setattr(server, "_runs", store)
    monkeypatch.setattr(server, "_jobs", {})
    monkeypatch.setattr(server, "_peers", {"index": None, "loading": False, "done": 0, "total": 0, "step_start": 0.0,
                                           "step_done": 0, "error": None, "failed_at": 0.0})
    # the shared HTTP client gets a temp cache too: tests never open the user's real cache
    monkeypatch.setattr(server, "_http_client", HttpClient(cache=Cache(tmp_path / "cache.sqlite")))
    return store


@pytest.fixture
def client():
    return TestClient(app)


def wait(client, run_id):
    for _ in range(100):
        job = client.get(f"/api/tag-runs/{run_id}").json()
        if job["status"] != "running":
            return job
        time.sleep(0.02)
    raise AssertionError("job did not finish")


def fake_result():
    best = analysis(60, "Best Sim", appid=1)
    best.histogram = [HistPoint(date=1_700_000_000, up=10, down=5)]
    dlc = analysis(90, "Some DLC", [flag("not_game", "high")], appid=3)
    return TagResult(n_tag_games=50, candidates=[best.game], analyses=[analysis(20, "Other", appid=2), best, dlc],
                     not_games=["Soundtrack (music)"])


def test_index_and_static(client):
    html = client.get("/")
    assert html.status_code == 200 and "/static/app.js" in html.text and "three" not in html.text  # no CDN
    for f in ["app.js", "map2d.js", "palette.js", "style.css"]:
        assert client.get(f"/static/{f}").status_code == 200


def test_tag_run_ranks_and_serializes(client, monkeypatch):
    calls = []

    def fake_run_tag(http, tag, *args):
        calls.append((tag, args))
        args[-2]("Analyzing Best Sim", 1, 2)  # progress callback works
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", fake_run_tag)
    started = client.post("/api/tag-runs", json={"tags": ["Job Simulator"], "lo": 10, "hi": 60}).json()
    assert started["notices"] == []  # sensible filters: no pre-run warnings
    run_id = started["id"]
    job = wait(client, run_id)
    assert job["status"] == "done" and job["error"] is None
    res = job["result"]
    assert [g["game"]["name"] for g in res["games"]] == ["Best Sim", "Other"]  # ranked, DLC excluded
    g = res["games"][0]
    assert g["store_url"].endswith("/app/1/") and g["box"]["revenue_mid"] > 0
    assert g["mining"]["categories"][0]["code"] == "bugs" and g["has_histogram"] is True
    assert [p["label"] for p in g["score_explained"]["parts"]] == ["Similar games' hits", "Demand", "Dissatisfaction",
                                                                   "Fixability"]
    assert res["not_games"] == ["Soundtrack (music)"] and res["n_tag_games"] == 50
    assert any(n["level"] == "success" and "Best Sim" in n["message"] for n in res["notices"])
    assert calls[0][0] == ["Job Simulator"] and calls[0][1][1:3] == (10, 60)
    assert res["max_games"] == 15
    assert res["narrow"] == {"tags": [], "total": 2}  # the fake games have no tags

    md = client.get(f"/api/tag-runs/{run_id}/report.md")
    assert md.status_code == 200 and md.text.startswith("# Underserved Audience Report: Job Simulator")
    assert 'filename="job-simulator.md"' in md.headers["content-disposition"]


def test_unknown_tag_is_error(client, monkeypatch):
    def unknown(*a):
        raise pipeline.UnknownTag("Nope")

    monkeypatch.setattr(pipeline, "run_tag", unknown)
    monkeypatch.setattr(notices, "known_tags", lambda http: [])  # no network in tests
    job = wait(client, client.post("/api/tag-runs", json={"tags": ["Crafting", "Nope"]}).json()["id"])
    assert job["status"] == "error" and job["error"]["title"] == "Tag not found"
    assert "Job Simulator" in job["error"]["hint"]  # tells the user what to type instead
    assert "'Nope'" in job["error"]["message"]  # names the bad tag, not the whole search


def test_pipeline_exception_is_reported(client, monkeypatch):
    def boom(*a):
        raise RuntimeError("SteamSpy down")

    monkeypatch.setattr(pipeline, "run_tag", boom)
    job = wait(client, client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"])
    assert job["status"] == "error" and "SteamSpy down" in job["error"]["message"]


@pytest.mark.parametrize("body", [{"tags": ["X"], "lo": 80, "hi": 20}, {"tags": ["X"], "hi": 101}, {"tags": [""]},
                                  {"tags": []}, {"tags": list("ABCDEF")}, {"tag": "X"}])
def test_invalid_request_422(client, body):
    assert client.post("/api/tag-runs", json=body).status_code == 422


def test_multi_tag_run_uses_label(client, monkeypatch):
    calls = []
    monkeypatch.setattr(pipeline, "run_tag", lambda http, tags, *a: calls.append(tags) or fake_result())
    run_id = client.post("/api/tag-runs", json={"tags": ["Crafting", "Survival"]}).json()["id"]
    job = wait(client, run_id)
    assert calls == [["Crafting", "Survival"]]
    assert job["result"]["tag"] == "Crafting + Survival" and job["result"]["tags"] == ["Crafting", "Survival"]
    md = client.get(f"/api/tag-runs/{run_id}/report.md")
    assert md.text.startswith("# Underserved Audience Report: Crafting + Survival")
    assert 'filename="crafting-survival.md"' in md.headers["content-disposition"]


def test_too_many_tags_message(client):
    res = client.post("/api/tag-runs", json={"tags": list("ABCDEF")})
    assert res.status_code == 422 and res.json()["detail"].startswith("Steam tags:")


def test_unknown_run_404(client):
    assert client.get("/api/tag-runs/nope").status_code == 404


def test_game_endpoint(client, monkeypatch):
    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: analysis(42, "Solo", appid=appid) if appid == 5 else None)
    ok = client.get("/api/games/5")
    assert ok.status_code == 200 and ok.json()["game"]["name"] == "Solo"
    assert isinstance(ok.json()["notices"], list)
    missing = client.get("/api/games/6")
    assert missing.status_code == 404 and missing.json()["notice"]["title"] == "Game not found"


def test_pre_run_notices(client, monkeypatch):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    body = {"tags": ["X"], "min_reviews": 20, "lo": 0, "hi": 90, "max_games": 50, "reviews": 500}
    titles = {n["title"] for n in client.post("/api/tag-runs", json=body).json()["notices"]}
    assert titles == {"Demand not proven", "Above 70% isn't underserved", "Very low ratings included",
                      "This may take a while"}


def test_validation_message_is_readable(client):
    res = client.post("/api/tag-runs", json={"tags": ["X"], "lo": 80, "hi": 20})
    assert res.status_code == 422
    assert "'% positive from' must not be higher than '% positive to'" in res.json()["detail"]
    res = client.post("/api/tag-runs", json={"tags": ["X"], "max_games": 99})
    assert res.json()["detail"].startswith("Games to analyze:")


def test_game_network_error_is_friendly(client, monkeypatch):
    import httpx

    def down(*a):
        raise httpx.ConnectError("boom", request=httpx.Request("GET", "https://steamspy.com/api.php"))

    monkeypatch.setattr(pipeline, "analyze_game", down)
    res = client.get("/api/games/5")
    assert res.status_code == 502 and res.json()["notice"]["title"] == "Can't reach steamspy.com"


def test_regional_prices_endpoint(client, monkeypatch):
    from market_researcher import regional
    from market_researcher.models import RegionalPrice

    p = RegionalPrice(country="jp", currency="JPY", initial_cents=160000, final_cents=160000, text="¥ 1,600")
    monkeypatch.setattr(pipeline, "regional_prices", lambda http, appid: pipeline.RegionalPrices(
        rows=regional.compare({"jp": p, "kp": None}, {"JPY": 160}), rates_date="Fri, 20 Nov 2026 00:02:32 +0000"))
    data = client.get("/api/games/5/prices").json()
    assert data["rows"][0]["price"]["text"] == "¥ 1,600" and data["rows"][0]["usd"] == 10.0
    assert data["rows"][1]["price"] is None and data["rates_date"].startswith("Fri") and data["notices"] == []


def test_regional_prices_network_error_is_friendly(client, monkeypatch):
    import httpx

    def down(*a):
        raise httpx.ConnectError("boom", request=httpx.Request("GET", "https://store.steampowered.com/api/appdetails"))

    monkeypatch.setattr(pipeline, "regional_prices", down)
    res = client.get("/api/games/5/prices")
    assert res.status_code == 502 and res.json()["notice"]["title"] == "Can't reach store.steampowered.com"


def test_lost_run_message(client):
    assert "restarted" in client.get("/api/tag-runs/nope").json()["detail"]


def test_tags_endpoint(client, monkeypatch):
    from market_researcher.web import server

    monkeypatch.setattr(server.steam_store, "tag_names", lambda http: ["Colony Sim", "Job Simulator"])
    assert client.get("/api/tags").json() == {"tags": ["Colony Sim", "Job Simulator"]}

    def down(http):
        raise RuntimeError("https://api.steampowered.com/x redirected to '/'; endpoint unavailable")

    monkeypatch.setattr(server.steam_store, "tag_names", down)
    res = client.get("/api/tags")
    assert res.status_code == 502 and res.json()["notice"]["title"] == "Unexpected answer from api.steampowered.com"


def test_market_run(client, monkeypatch):
    from market_researcher.market import MarketStats, TagMarket

    stats = MarketStats(n_games=40, n_demand=10, n_underserved=4, n_well_served=2, median_rating=66,
                        underserved_revenue=1e6, gap=4 / 6)

    def fake(http, min_reviews, lo, hi, step):
        step("Reading tag Hot", 1, 2)
        return pipeline.MarketsResult(rows=[TagMarket(tag="Hot", stats=stats, entrants=40, hits=6), TagMarket(tag="New", stats=stats, entrants=3, hits=3)], failed=[("Broken", "down")],
                                      skipped=["Incremental"])

    monkeypatch.setattr(pipeline, "run_markets", fake)
    run_id = client.post("/api/market-runs", json={"min_reviews": 200}).json()["id"]
    for _ in range(100):
        job = client.get(f"/api/market-runs/{run_id}").json()
        if job["status"] != "running":
            break
        time.sleep(0.02)
    assert job["status"] == "done", job
    res = job["result"]
    assert res["rows"][0]["tag"] == "Hot" and res["rows"][0]["n_underserved"] == 4
    assert res["rows"][0]["hit_rate"] == 0.15 and res["rows"][1]["hit_rate"] is None  # under 10 entrants: too few
    assert res["skipped"] == ["Incremental"] and res["failed"][0]["tag"] == "Broken"
    assert res["min_reviews"] == 200
    assert client.get(f"/api/tag-runs/{run_id}").status_code == 404  # not a tag run


def test_tag_run_includes_market_and_recent_reviews(client, monkeypatch):
    from market_researcher.market import market_stats

    def fake_run_tag(http, tag, *args):
        r = fake_result()
        r.market = market_stats([r.analyses[0].game], 100, 5, 70)
        return r

    monkeypatch.setattr(pipeline, "run_tag", fake_run_tag)
    res = wait(client, client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"])["result"]
    assert res["market"]["n_games"] == 1 and res["well_served"] == 85
    best = res["games"][0]
    assert best["recent_reviews"] == 0 and best["recent_share"] == 0  # its only review month is old
    assert res["games"][1]["recent_share"] is None  # no histogram


# --- saved runs ---------------------------------------------------------------------------------

def test_finished_run_is_saved_and_survives_a_restart(client, monkeypatch, run_store):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    wait(client, client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"])
    runs = client.get("/api/runs").json()["runs"]
    assert [(r["kind"], r["label"], r["n"]) for r in runs] == [("tag", "Job Simulator", 2)]
    run_id = runs[0]["id"]

    monkeypatch.setattr(server, "_jobs", {})  # "restart": only the saved copy is left
    job = client.get(f"/api/tag-runs/{run_id}").json()
    assert job["status"] == "done" and [g["game"]["name"] for g in job["result"]["games"]] == ["Best Sim", "Other"]
    assert client.get(f"/api/tag-runs/{run_id}/report.md").status_code == 200
    assert client.get(f"/api/market-runs/{run_id}").status_code == 404  # wrong kind

    assert client.delete(f"/api/runs/{run_id}").status_code == 200
    assert client.get("/api/runs").json()["runs"] == []
    assert client.get(f"/api/tag-runs/{run_id}").status_code == 404
    assert client.delete(f"/api/runs/{run_id}").status_code == 404


def test_rerun_shows_score_changes(client, monkeypatch):
    scores = iter([{1: 60, 2: 20}, {1: 55, 2: 20, 4: 30}])

    def fake_run_tag(http, tags, *args):
        s = next(scores)
        return TagResult(n_tag_games=9, candidates=[], analyses=[analysis(v, f"G{k}", appid=k) for k, v in s.items()])

    monkeypatch.setattr(pipeline, "run_tag", fake_run_tag)
    first = wait(client, client.post("/api/tag-runs", json={"tags": ["A", "B"]}).json()["id"])["result"]
    assert first["compared"] is False and "score_change" not in first["games"][0]
    time.sleep(0.01)
    second = wait(client, client.post("/api/tag-runs", json={"tags": ["b", "A"]}).json()["id"])["result"]
    by_id = {g["game"]["appid"]: g for g in second["games"]}
    assert second["compared"] is True
    assert by_id[1]["score_change"] == -5 and by_id[1]["new"] is False
    assert by_id[2]["score_change"] == 0
    assert by_id[4]["new"] is True and by_id[4]["score_change"] is None


def test_different_filters_are_not_compared(client, monkeypatch):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    wait(client, client.post("/api/tag-runs", json={"tags": ["A"]}).json()["id"])
    other = wait(client, client.post("/api/tag-runs", json={"tags": ["A"], "min_reviews": 500}).json()["id"])
    assert other["result"]["compared"] is False


def test_ranking_csv(client, monkeypatch):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    run_id = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
    wait(client, run_id)
    res = client.get(f"/api/tag-runs/{run_id}/ranking.csv")
    assert res.status_code == 200 and 'filename="job-simulator.csv"' in res.headers["content-disposition"]
    lines = res.text.splitlines()
    assert lines[0].startswith("rank,appid,name,score,score_change,reviews,pct_positive,reviews_last_12_months")
    assert lines[1].startswith("1,1,Best Sim,60,,1000,40,0,")  # its only histogram month is long ago
    assert len(lines) == 3  # the DLC is excluded, like in the ranking


# --- cancel ---------------------------------------------------------------------------------------

def test_cancel_stops_a_running_search(client, monkeypatch, run_store):
    import threading
    stopped = threading.Event()

    def slow_run_tag(http, tags, *args):
        step = args[-2]
        try:
            for i in range(500):
                step("Analyzing", i, 500)
                time.sleep(0.01)
        except pipeline.Cancelled:
            stopped.set()
            raise
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", slow_run_tag)
    run_id = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    time.sleep(0.05)
    assert client.post(f"/api/tag-runs/{run_id}/cancel").json() == {"status": "cancelled"}
    assert client.get(f"/api/tag-runs/{run_id}").json()["status"] == "cancelled"  # at once
    assert stopped.wait(2)  # and the pipeline stops at its next step
    time.sleep(0.05)
    job = client.get(f"/api/tag-runs/{run_id}").json()
    assert job["status"] == "cancelled" and "result" not in job
    assert run_store.list() == []  # a cancelled run isn't saved


def test_cancel_after_finish_changes_nothing(client, monkeypatch):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    run_id = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    wait(client, run_id)
    assert client.post(f"/api/tag-runs/{run_id}/cancel").json() == {"status": "done"}
    assert client.post("/api/tag-runs/nope/cancel").status_code == 404


def test_page_files_are_revalidated(client):
    for path in ["/", "/static/app.js"]:
        assert client.get(path).headers["cache-control"] == "no-cache"


def test_page_versions_its_scripts(client):
    """A browser must never pair an old cached app.js with a newer page."""
    import re
    html = client.get("/").text
    v = re.search(r'src="/static/app\.js\?v=(\w+)"', html).group(1)
    assert f'href="/static/style.css?v={v}"' in html
    for f in ["palette.js", "map2d.js"]:  # imported by the scripts: versioned via the import map
        assert f'"/static/{f}": "/static/{f}?v={v}"' in html
    assert client.get(f"/static/app.js?v={v}").status_code == 200


def test_turkish_results_follow_the_request_language(client, monkeypatch):
    from market_researcher.i18n import _

    seen = []

    def fake_run_tag(http, tags, *args):
        seen.append(_("Analyzing games"))  # the job thread runs in the language that started it
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", fake_run_tag)
    tr = {"X-Lang": "tr"}
    started = client.post("/api/tag-runs", json={"tags": ["X"], "min_reviews": 20}, headers=tr).json()
    assert started["notices"][0]["title"] == "Talep kanıtlanmadı"
    run_id = started["id"]
    job = client.get(f"/api/tag-runs/{run_id}", headers=tr).json()
    while job["status"] == "running":
        time.sleep(0.02)
        job = client.get(f"/api/tag-runs/{run_id}", headers=tr).json()
    assert seen == ["Oyunlar analiz ediliyor"]
    parts = job["result"]["games"][0]["score_explained"]["parts"]
    assert [p["label"] for p in parts] == ["Benzer oyunların hitleri", "Talep", "Memnuniyetsizlik", "Düzeltilebilirlik"]
    assert any(n["title"] == "Analiz tamamlandı" for n in job["result"]["notices"])
    # the same saved result, asked for in English (or an unknown language), comes back in English
    for headers in ({}, {"X-Lang": "xx"}):
        en = client.get(f"/api/tag-runs/{run_id}", headers=headers).json()["result"]
        assert en["games"][0]["score_explained"]["parts"][1]["label"] == "Demand"


def test_turkish_validation_and_game_not_found(client, monkeypatch):
    res = client.post("/api/tag-runs?lang=tr", json={"tags": ["X"], "max_games": 99})
    assert res.json()["detail"].startswith("Analiz edilecek oyun:")
    monkeypatch.setattr(pipeline, "analyze_game", lambda *a: None)
    assert client.get("/api/games/6", headers={"X-Lang": "tr"}).json()["notice"]["title"] == "Oyun bulunamadı"


def test_eta_follows_the_pace_of_the_current_step():
    assert server.eta(done=3, total=15, done0=0, since=0, now=30) == 120  # 10 s each, 12 to go
    assert server.eta(done=8, total=10, done0=5, since=100, now=130) == 20  # counted from the step's start
    assert server.eta(done=0, total=15, done0=0, since=0, now=30) is None  # nothing done yet: no pace
    assert server.eta(done=2, total=15, done0=0, since=0, now=1) is None  # too early to tell
    assert server.eta(done=15, total=15, done0=0, since=0, now=30) is None  # finished


def test_running_job_reports_eta(client, monkeypatch):
    import threading

    clock = [0.0]
    release = threading.Event()

    def run_tag(http, tags, *args):
        on_step = args[-2]
        on_step("Analyzing games", 0, 5)  # the step starts at t=0
        clock[0] = 20.0
        on_step("Analyzing games", 1, 5)
        release.wait(5)
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", run_tag)
    monkeypatch.setattr(server, "_now", lambda: clock[0])
    run_id = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    for _ in range(100):
        job = client.get(f"/api/tag-runs/{run_id}").json()
        if job["done"] == 1:
            break
        time.sleep(0.02)
    release.set()
    assert job["done"] == 1 and job["eta"] == 80  # 20 s for the first game, 4 to go
    assert wait(client, run_id)["eta"] is None


# --- shortlist ------------------------------------------------------------------------------------

def test_game_json_prices_revenue_by_review_language():
    from market_researcher.models import LanguagePrice

    a = fake_result().analyses[0]
    assert server.game_json(a)["price_basis"] == ""
    before = server.game_json(a)["box"]["revenue_mid"]
    a.game.language_prices = [LanguagePrice(language="turkish", share=0.5, usd=0.0)]
    g = server.game_json(a)
    assert g["box"]["revenue_mid"] == pytest.approx(before / 2) and "50% of reviews in Turkish" in g["price_basis"]
    assert g["price"] == a.game.base_price


def test_shortlist_star_note_csv_and_remove(client, monkeypatch, run_store):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    run_id = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
    wait(client, run_id)
    assert client.get("/api/shortlist").json() == {"games": []}

    games = client.put("/api/shortlist/1", json={"run_id": run_id}).json()["games"]
    assert [(g["appid"], g["name"], g["score"], g["source"], g["note"]) for g in games] == [
        (1, "Best Sim", 60, "Job Simulator", "")]
    a = fake_result().analyses[0]
    revenue = boxmethod.estimate(a.game).revenue_mid
    assert games[0]["net_revenue"] == revenue > 0
    assert client.put("/api/shortlist/1", json={"note": "  great idea  "}).json()["games"][0]["note"] == "great idea"

    csv = client.get("/api/shortlist.csv")
    assert 'filename="shortlist.csv"' in csv.headers["content-disposition"]
    lines = csv.text.splitlines()
    assert lines[0].startswith("appid,name,score,pct_positive") and lines[1].startswith("1,Best Sim,60,40,")
    assert "great idea" in lines[1]

    monkeypatch.setattr(server, "_jobs", {})  # restart: the shortlist is in the runs DB
    assert client.get("/api/shortlist").json()["games"][0]["note"] == "great idea"

    # Starred before snapshots kept today's revenue: filled once from the saved run, the note stays.
    old = {k: v for k, v in server._runs.shortlist()[0].items() if k not in ("appid", "added", "note", "net_revenue")}
    server._runs.star(1, {**old, "revenue": 123.0})  # the gross, as saved before #48
    assert "net_revenue" not in server._runs.shortlist()[0]
    g = client.get("/api/shortlist").json()["games"][0]
    assert (g["net_revenue"], g["note"]) == (revenue, "great idea")
    assert server._runs.shortlist()[0]["net_revenue"] == revenue and "revenue" not in server._runs.shortlist()[0]
    # Its run is gone, or it was starred by AppID: the snapshot's reviews x Steam's price.
    from market_researcher.models import AppDetails
    from market_researcher.sources import steam_store
    store = {"d": None}
    monkeypatch.setattr(steam_store, "app_details", lambda http, appid: store["d"])
    server._runs.star(1, {**old, "run_id": "gone"})
    assert client.get("/api/shortlist").json()["games"][0]["net_revenue"] is None  # no price: not saved, tried again
    store["d"] = AppDetails(appid=1, type="game", name="Best Sim", price_initial_cents=1999)
    expected = boxmethod.estimate(a.game.model_copy(update={"initial_price_cents": 1999})).revenue_mid
    assert client.get("/api/shortlist").json()["games"][0]["net_revenue"] == expected
    assert server._runs.shortlist()[0]["net_revenue"] == expected
    server._runs.star(1, {**old, "run_id": None, "source": "AppID"})
    store["d"] = AppDetails(appid=1, type="game", name="Best Sim", is_free=True)
    assert client.get("/api/shortlist").json()["games"][0]["net_revenue"] == 0  # F2P
    server._runs.star(1, {**old, "net_revenue": revenue})

    assert client.delete("/api/shortlist/1").json() == {"games": []}
    assert client.delete("/api/shortlist/1").status_code == 404
    assert client.put("/api/shortlist/1", json={"note": "x"}).status_code == 404
    assert client.put("/api/shortlist/99", json={"run_id": run_id}).status_code == 404  # not in the run
    assert client.put("/api/shortlist/1", json={"run_id": "nope"}).status_code == 404


def test_shortlist_compare(client, monkeypatch, run_store):
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    monkeypatch.setattr(server, "_single", {})
    run_id = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
    wait(client, run_id)
    client.put("/api/shortlist/1", json={"run_id": run_id})
    client.put("/api/shortlist/2", json={"run_id": run_id})
    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: analysis(45, "Lone Game", appid=appid))
    client.get("/api/games/777")
    client.put("/api/shortlist/777", json={})

    # Each game as it was in its run (or its analysis by AppID), in the order asked, with full details.
    games = client.get("/api/shortlist/compare?appid=2&appid=1&appid=777").json()["games"]
    assert [(g["game"]["name"], g["source"]) for g in games] == [
        ("Other", "Job Simulator"), ("Best Sim", "Job Simulator"), ("Lone Game", "AppID")]
    assert games[1]["opportunity"]["score"] == 60 and games[1]["box"]["revenue_mid"] > 0
    assert games[1]["mining"]["categories"] and "penalties" in games[1]["score_explained"]

    # The run is gone: the game is analyzed again.
    client.delete(f"/api/runs/{run_id}")
    monkeypatch.setattr(server, "_jobs", {})
    assert client.get("/api/shortlist/compare?appid=1").json()["games"][0]["game"]["name"] == "Lone Game"
    assert client.get("/api/shortlist/compare?appid=1&appid=5").status_code == 404  # not starred


def test_one_http_client_for_the_whole_server(monkeypatch, client):
    """A search and a lookup share one client, so one per-host rate limit covers both."""
    seen = []
    monkeypatch.setattr(pipeline, "run_tag", lambda http, *a: seen.append(http) or fake_result())
    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: seen.append(http) or analysis(42, "Solo", appid=appid))
    wait(client, client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"])
    client.get("/api/games/5")
    assert len(seen) == 2 and seen[0] is seen[1] is server._http()


def test_star_a_game_analyzed_by_appid(client, monkeypatch):
    monkeypatch.setattr(server, "_single", {})
    assert client.put("/api/shortlist/777", json={}).status_code == 404  # not analyzed yet
    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: analysis(45, "Lone Game", appid=appid))
    assert client.get("/api/games/777").status_code == 200
    games = client.put("/api/shortlist/777", json={}).json()["games"]
    assert games[0]["name"] == "Lone Game" and games[0]["source"] == "AppID" and games[0]["run_id"] is None


def test_job_status_counts_steps(client, monkeypatch):
    import threading

    release = threading.Event()

    def run_tag(http, tags, *args):
        on_step = args[-2]
        for done in range(3):
            on_step("Listing", done, 3)  # step 1
        on_step("Analyzing games", 0, 5)  # step 2: the bar starts over
        on_step("Analyzing games", 1, 5)
        release.wait(5)
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", run_tag)
    run_id = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    for _ in range(100):
        job = client.get(f"/api/tag-runs/{run_id}").json()
        if job["done"] == 1:
            break
        time.sleep(0.02)
    release.set()
    assert job["step"] == 2
    wait(client, run_id)


# --- live per-game list and the slow-review warning --------------------------------------------------

def test_running_search_lists_its_games_and_warns_once_when_reviews_stall(client, monkeypatch):
    import threading
    clock = [100.0]
    monkeypatch.setattr(server, "_now", lambda: clock[0])
    go, at_reviews = threading.Event(), threading.Event()
    best = fake_result().analyses[1]

    def run_tag(http, tags, *args):
        on_game = args[-1]
        on_game(9, "Not A Game", "store", 0, 0, None)
        on_game(1, "Best Sim", "store", 0, 0, None)  # the previous store check ended: 9 is dropped
        on_game(1, "Best Sim", "reviews", 100, 400, None)
        on_game(2, "Other", "done", 0, 0, None)  # failed
        on_game(3, "Best Sim copy", "done", 0, 0, best)
        at_reviews.set()
        go.wait(2)
        on_game(1, "Best Sim", "done", 0, 0, best)
        return fake_result()

    monkeypatch.setattr(pipeline, "run_tag", run_tag)
    run_id = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    assert at_reviews.wait(2)
    job = client.get(f"/api/tag-runs/{run_id}").json()
    games = {g["appid"]: g for g in job["games"]}
    assert set(games) == {1, 2, 3} and "slow" not in job
    assert (games[1]["stage"], games[1]["done"], games[1]["total"]) == ("reviews", 100, 400)
    assert games[2]["stage"] == "failed" and games[1]["revenue"] is None
    assert games[3]["revenue"] == boxmethod.estimate(best.game).revenue_mid > 0
    clock[0] += server.SLOW_REVIEW_SECONDS
    job = client.get(f"/api/tag-runs/{run_id}").json()
    assert job["slow"]["title"] == "Steam's review service is slow"
    assert "slow" not in client.get(f"/api/tag-runs/{run_id}").json()  # once only
    go.set()
    done = wait(client, run_id)
    assert "games" not in done


def test_game_json_has_verdict_why_and_checks():
    data = server.game_json(fake_result().analyses[1])
    assert data["verdict"] == "Similar games sometimes became hits" and data["why"].endswith(".")  # 60
    assert any(c["code"] == "netcode" for c in data["checks"])


def test_cache_size_warning_and_cleanup(client, monkeypatch):
    from market_researcher import config
    cache = server._http().cache
    cache.set("old", {"a": "x" * 100_000}, ttl=-1)
    cache.set("fresh", {"b": 1}, ttl=1000)
    body = client.get("/api/cache").json()
    assert body["expired"] == 1 and body["bytes"] > 0 and body["warn"] is None
    monkeypatch.setattr(config, "CACHE_WARN_BYTES", 0)
    warn = client.get("/api/cache", headers={"X-Lang": "tr"}).json()["warn"]
    assert warn["level"] == "warning" and "Önbellek" in warn["title"]

    pruned = client.post("/api/cache/prune").json()
    assert pruned["removed"] == 1 and pruned["expired"] == 0 and pruned["bytes"] < body["bytes"]
    assert client.post("/api/cache/clear").json()["removed"] == 1
    assert client.post("/api/cache/everything").status_code == 422


def test_cache_cleanup_waits_for_a_running_search(client):
    server._jobs["x"] = server.Job(kind="tag", request=None)
    res = client.post("/api/cache/clear")
    assert res.status_code == 409 and res.json()["notice"]["title"] == "A search is running"


def test_only_recent_finished_jobs_stay_in_memory(client, monkeypatch):
    monkeypatch.setattr(server, "JOBS_KEEP", 2)
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    ids = [client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"] for _ in range(3)]
    for i in ids:
        wait(client, i)
    assert len(server._jobs) == 2
    # the dropped one is saved: it reloads from the runs DB (and pushes out the least recently used)
    job = client.get(f"/api/tag-runs/{ids[0]}").json()
    assert job["status"] == "done" and [g["game"]["name"] for g in job["result"]["games"]] == ["Best Sim", "Other"]
    assert len(server._jobs) == 2 and ids[0] in server._jobs


def test_a_run_whose_summary_is_being_written_stays_in_memory(client, monkeypatch, run_store):
    monkeypatch.setattr(server, "JOBS_KEEP", 1)
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    first = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
    wait(client, first)

    def write(*args, **kw):  # while the model writes, another search finishes
        other = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
        wait(client, other)
        assert first in server._jobs  # pinned: not dropped for the newer run
        return OpportunitySummary(pitch="A pitch.", model="m")

    monkeypatch.setattr(server.summary, "write", write)
    assert client.post(f"/api/tag-runs/{first}/summary").json()["summary"]["pitch"] == "A pitch."
    assert run_store.load(first)["result"].summaries["en"].pitch == "A pitch."
    assert server._pinned == {}


def _wait_track(client, run_id):
    for _ in range(200):
        job = client.get(f"/api/tag-runs/{run_id}").json()
        if job["result"]["track"] is not None or (job.get("track_progress") or {}).get("error"):
            return job
        time.sleep(0.02)
    raise AssertionError("track record not measured")


def test_track_record_is_measured_once_and_saved(client, monkeypatch, run_store):
    from market_researcher.market import TrackRecord
    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    calls = []

    def measure(http, tags, on_step):
        calls.append(tags)
        on_step("Reading review histories", 1, 2)
        return TrackRecord(start=2022 * 12 + 10, entrants=40, hits=6, sold=12)

    monkeypatch.setattr(pipeline, "track_record", measure)
    run_id = client.post("/api/tag-runs", json={"tags": ["Job Simulator"]}).json()["id"]
    assert wait(client, run_id)["result"]["track"] is None
    assert client.post(f"/api/tag-runs/{run_id}/track").json() == {"started": True}
    track = _wait_track(client, run_id)["result"]["track"]
    assert track["hits"] == 6 and track["enough"] and track["first"] == "2022-11"
    assert track["text"].startswith("Track record: 6 of 40 games released 2022-11 to 2024-10 became hits (15%")
    assert client.post(f"/api/tag-runs/{run_id}/track").json() == {"started": False} and len(calls) == 1
    assert run_store.load(run_id)["result"].track.hits == 6  # saved with the run


def test_track_record_waits_for_the_run_and_reports_errors(client, monkeypatch):
    def broken(http, tags, on_step):
        raise RuntimeError("boom")

    monkeypatch.setattr(pipeline, "track_record", broken)
    server._jobs["x"] = server.Job(kind="tag", request=server.TagRunRequest(tags=["Job Simulator"]))
    assert client.post("/api/tag-runs/x/track").status_code == 409
    server._jobs["x"].status, server._jobs["x"].result = "done", fake_result()
    assert client.post("/api/tag-runs/x/track").json() == {"started": True}
    assert _wait_track(client, "x")["track_progress"]["error"]["title"]
    assert client.post("/api/tag-runs/x/track").json() == {"started": True}  # a failed measure can be retried


def test_a_search_stops_the_track_record(client, monkeypatch):
    from market_researcher.market import TrackRecord
    seen = []

    def measure(http, tags, on_step):
        server._jobs["other"] = server.Job(kind="tag", request=server.TagRunRequest(tags=["Survival"]))
        try:
            on_step("Reading review histories", 1, 2)
        except pipeline.Cancelled:
            seen.append("cancelled")
            raise
        return TrackRecord(start=0)

    monkeypatch.setattr(pipeline, "track_record", measure)
    server._jobs["x"] = server.Job(kind="tag", request=server.TagRunRequest(tags=["Job Simulator"]), status="done",
                                   result=fake_result())
    client.post("/api/tag-runs/x/track")
    for _ in range(100):
        if server._jobs["x"].measuring is None and seen:
            break
        time.sleep(0.02)
    assert seen == ["cancelled"] and server._jobs["x"].result.track is None and server._jobs["x"].measuring is None


def test_summary_of_a_game_opened_by_appid(client, monkeypatch):
    from market_researcher.models import GameSummary

    monkeypatch.setattr(server, "_single", {})
    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: analysis(42, "Solo", appid=appid))
    monkeypatch.setattr(server.pipeline, "review_sample", lambda http, appid, kind, limit: [])
    calls = []
    monkeypatch.setattr(server.summary, "write_game", lambda a, negative, lang, **kw: calls.append(lang) or GameSummary(
        why=f"Why ({lang})", model="m"))
    assert client.post("/api/games/5/summary").status_code == 404  # not analyzed yet
    assert client.get("/api/games/5").json()["summary"] is None
    assert client.post("/api/games/5/summary").json()["summary"]["why"] == "Why (en)"
    assert client.post("/api/games/5/summary").json()["summary"]["why"] == "Why (en)" and calls == ["en"]  # once
    assert client.get("/api/games/5").json()["summary"]["why"] == "Why (en)"  # shown when the game is opened again
    assert client.get("/api/games/5", headers={"X-Lang": "tr"}).json()["summary"] is None  # per language
    assert client.post("/api/games/5/summary?fresh=1").json()["summary"]["why"] == "Why (en)"  # Rewrite
    assert calls == ["en", "en"]
    monkeypatch.setattr(server, "_single", {})  # the app restarted: the analysis is gone, the summary is saved
    assert client.get("/api/games/5").json()["summary"]["why"] == "Why (en)"


def test_rewrite_writes_a_run_games_summary_again(client, monkeypatch, run_store):
    from market_researcher.models import GameSummary

    monkeypatch.setattr(pipeline, "run_tag", lambda *a: fake_result())
    monkeypatch.setattr(server.pipeline, "review_sample", lambda http, appid, kind, limit: [])
    calls = []

    def write_game(a, negative, lang, **kw):
        calls.append(1)
        return GameSummary(why=f"Take {len(calls)}", model="m")

    monkeypatch.setattr(server.summary, "write_game", write_game)
    job = client.post("/api/tag-runs", json={"tags": ["X"]}).json()["id"]
    while client.get(f"/api/tag-runs/{job}").json()["status"] == "running":
        time.sleep(0.05)
    appid = client.get(f"/api/tag-runs/{job}").json()["result"]["games"][0]["game"]["appid"]
    url = f"/api/tag-runs/{job}/games/{appid}/summary"
    assert client.post(url).json()["summary"]["why"] == "Take 1"
    assert client.post(url).json()["summary"]["why"] == "Take 1"  # saved: not written again
    assert client.post(url + "?fresh=1").json()["summary"]["why"] == "Take 2"  # Rewrite
    assert client.post(url).json()["summary"]["why"] == "Take 2"  # and the new one is saved


def similar_games(n=10, hits=4):
    """Rated games for peers.build: n released 3 years ago with tags 1 and 2, `hits` of them hits; the analyzed
    games 1 and 2 have tags 1, 2, 3."""
    import datetime as dt

    from market_researcher.models import Game

    old = dt.date.today() - dt.timedelta(days=3 * 365)
    rows = [Game(appid=100 + i, name=f"P{i}", positive=900 if i < hits else 10, negative=10, tag_ids=[1, 2],
                 release_date=old) for i in range(n)]
    return rows + [Game(appid=k, name=f"G{k}", positive=400, negative=600, tag_ids=[1, 2, 3]) for k in (1, 2)]


def test_scores_fill_in_once_every_game_is_read(client, monkeypatch, run_store):
    """#12: a run finishes unscored; the server reads every rated game once in the background, then scores the
    run when it is next asked for and saves it."""
    import threading

    from market_researcher import peers

    unscored = [analysis(None, "Late", appid=1), analysis(None, "Later", appid=2)]
    unscored[1].game.positive = 5000  # more reviews: first among equal scores
    monkeypatch.setattr(pipeline, "run_tag", lambda http, tag, *a: TagResult(
        n_tag_games=2, candidates=[x.game for x in unscored], analyses=unscored))
    gate, reads = threading.Event(), []

    def read(http, on_step=None):
        reads.append(1)
        on_step("Reading", 3, 10)
        assert gate.wait(5)
        return peers.build(similar_games(), {1: "Sim", 2: "Casual", 3: "Indie"})

    monkeypatch.setattr(pipeline, "read_peers", read)
    run_id = client.post("/api/tag-runs", json={"tags": ["Sim"]}).json()["id"]
    job = wait(client, run_id)
    res = job["result"]
    assert [g["opportunity"]["score"] for g in res["games"]] == [None, None]
    assert res["games"][0]["score_explained"]["pending"] and res["peers"]["loading"]
    assert "Scores not measured yet" in [n["title"] for n in res["notices"]]
    gate.set()
    for _ in range(100):
        res = client.get(f"/api/tag-runs/{run_id}").json()["result"]
        if res["games"][0]["opportunity"]["score"] is not None:
            break
        time.sleep(0.02)
    assert [g["game"]["name"] for g in res["games"]] == ["Later", "Late"]  # same niche, same score: by reviews
    assert [g["opportunity"]["score"] for g in res["games"]] == [100, 100]  # 4 of 10: 40%, over the 25% cap
    assert res["games"][0]["opportunity"]["peers"]["tags"] == ["Sim", "Casual", "Indie"]
    assert len(reads) == 1  # read once, shared
    assert run_store.load(run_id)["result"].analyses[0].opportunity.peers is not None  # saved with the scores


def test_a_game_by_appid_is_scored_when_the_list_is_ready(client, monkeypatch):
    from market_researcher import peers

    monkeypatch.setattr(pipeline, "analyze_game", lambda http, appid, n: analysis(None, "Solo", appid=1))
    monkeypatch.setattr(server, "_peers", {**server._peers, "index": peers.build(
        similar_games(hits=2), {1: "Sim", 2: "Casual", 3: "Indie"})})
    data = client.get("/api/games/1").json()
    assert data["opportunity"]["score"] == pytest.approx(80) and data["peers"]["ready"]  # 2 of 10: 20% / 25%
    assert data["verdict"] == "Similar games often became hits"
