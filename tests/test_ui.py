"""Phase 13: the UI service and server use the core correctly."""
import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from motif_finder import find_motifs                 # noqa: E402
from motif_finder.oracle import oracle_find_all      # noqa: E402
from ui import app, service                          # noqa: E402


# ------------------------------------------------------------- service
def test_service_matches_core_and_oracle():
    r = service.run_search("ATATA", "ATA")
    assert r["ok"] and r["positions"] == [0, 2] == oracle_find_all("ATATA", "ATA")
    assert (r["comparisons"], r["windows"], r["matches"]) == (7, 3, 2)
    core = find_motifs("ATATA", "ATA")
    assert r["comparisons"] == core.comparisons


def test_service_bounds_for_progress_bar():
    r = service.run_search("AAAAAAAA", "AAAT")
    assert (r["best_case"], r["worst_case"], r["comparisons"]) == (5, 20, 20)


def test_service_clean_option():
    ok = service.run_search("at at\na", "ata", clean=True)
    assert ok["ok"] and ok["sequence"] == "ATATA" and ok["positions"] == [0, 2]
    strict = service.run_search("atata", "ATA", clean=False)
    assert not strict["ok"] and strict["field"] == "sequence"


def test_service_friendly_errors():
    assert service.run_search("ACGN", "AC")["field"] == "sequence"
    bad = service.run_search("ACGT", "")
    assert not bad["ok"] and bad["field"] == "motif" and "empty" in bad["error"]
    assert not service.run_search("ACGT", "AU")["ok"]


def test_service_motif_longer_and_empty_sequence():
    for seq, motif in [("ACG", "ACGT"), ("", "A")]:
        r = service.run_search(seq, motif)
        assert r["ok"] and r["positions"] == [] and r["comparisons"] == 0
        assert r["windows"] == 0 and r["trace"] == []


def test_service_trace_shape_and_totals():
    r = service.run_search("ATATA", "ATA")
    assert [s["matched"] for s in r["trace"]] == [True, False, True]
    assert sum(len(s["equal"]) for s in r["trace"]) == r["comparisons"]
    assert [s["window"] for s in r["trace"]] == ["ATA", "TAT", "ATA"]
    assert service.run_search("ATATA", "ATA", trace=False)["trace"] is None


def test_service_trace_limits():
    big = service.run_search("A" * 600, "AAAT")
    assert big["trace"] is not None and len(big["trace"]) == service.MAX_TRACE_STEPS
    assert big["trace_truncated"] is True
    huge = service.run_search("A" * 20000, "A" * 8)
    assert huge["ok"] and huge["trace"] is None and huge["trace_note"]


def test_service_refuses_oversized_search():
    r = service.run_search("A" * 5000, "A" * 2000)
    assert not r["ok"] and "too large" in r["error"]


def test_service_agrees_with_oracle_on_random_inputs():
    import random
    rng = random.Random(9)
    for _ in range(100):
        seq = "".join(rng.choice("AC") for _ in range(rng.randint(0, 40)))
        motif = "".join(rng.choice("AC") for _ in range(rng.randint(1, 5)))
        assert service.run_search(seq, motif)["positions"] == oracle_find_all(seq, motif)


# -------------------------------------------------------------- server
@pytest.fixture(scope="module")
def base_url():
    server = app.make_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def post(url, payload, raw=False):
    data = payload if raw else json.dumps(payload).encode()
    req = urllib.request.Request(url + "/api/search", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read())


def test_server_serves_page(base_url):
    with urllib.request.urlopen(base_url + "/") as r:
        html = r.read().decode()
        assert r.status == 200 and "Exact Motif Finder" in html
        assert "text/html" in r.headers["Content-Type"]


def test_server_search_api(base_url):
    status, body = post(base_url, {"sequence": "ATATA", "motif": "ATA"})
    assert status == 200 and body["ok"] and body["positions"] == [0, 2]


def test_server_reports_validation_error(base_url):
    status, body = post(base_url, {"sequence": "AXG", "motif": "A", "clean": False})
    assert status == 200 and body["ok"] is False and "invalid" in body["error"]


def test_server_rejects_bad_requests(base_url):
    assert post(base_url, b"not json", raw=True)[0] == 400
    assert post(base_url, {"sequence": 5, "motif": "A"})[0] == 400
    assert post(base_url, {"sequence": "A"})[0] == 400
    assert post(base_url, b"", raw=True)[0] == 413
    with pytest.raises(urllib.error.HTTPError) as err:
        urllib.request.urlopen(base_url + "/nope")
    assert err.value.code == 404


def test_server_is_local_only(base_url):
    server = app.make_server(0)
    try:
        assert server.server_address[0] == "127.0.0.1"
    finally:
        server.server_close()
