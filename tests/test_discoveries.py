import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "discoveries_sample.json"
LIVE = ROOT / "research" / "discoveries" / "discoveries.json"


def _load():
    spec = importlib.util.spec_from_file_location("validate_discoveries", ROOT / "research" / "validate_discoveries.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = _load()


def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def issue_ids():
    reg = json.loads((ROOT / "research" / "open_issues.json").read_text(encoding="utf-8"))
    return {i["id"] for i in reg["issues"]}


def test_live_file_valid():
    doc = json.loads(LIVE.read_text(encoding="utf-8"))
    assert V.validate(doc, issue_ids()) == []


def test_fixture_valid_and_covers_every_kind_and_paper():
    doc = fixture()
    assert V.validate(doc, issue_ids()) == []
    assert {e["kind"] for e in doc["entries"]} == set(V.KINDS)
    assert {e["paper"] for e in doc["entries"]} == set(V.PAPERS)
    assert {e["status"] for e in doc["entries"]} == set(V.STATUSES)


def test_empty_entries_valid():
    assert V.validate({"schema": 1, "updated": "2026-12-08", "entries": []}) == []


def _errors(mutate):
    doc = fixture()
    mutate(doc)
    return V.validate(doc, issue_ids())


def test_duplicate_id_rejected():
    def m(d): d["entries"][1]["id"] = d["entries"][0]["id"]
    assert any("duplicate id" in e for e in _errors(m))


def test_bad_enums_rejected():
    for key, bad in (("paper", "DBES"), ("kind", "idea"), ("evidence_tier", "PROVEN"), ("status", "done")):
        errs = _errors(lambda d: d["entries"][0].__setitem__(key, bad))
        assert any(key in e for e in errs), key


def test_id_and_date_rules():
    assert any("bad id" in e for e in _errors(lambda d: d["entries"][0].__setitem__("id", "D-1")))
    assert any("bad date" in e for e in _errors(lambda d: d["entries"][0].__setitem__("date", "2026-13-40")))
    assert any("does not match" in e for e in _errors(lambda d: d["entries"][0].__setitem__("date", "2026-12-01")))


def test_sources_need_http_url_and_title():
    assert any("url" in e for e in _errors(lambda d: d["entries"][0]["sources"][0].__setitem__("url", "javascript:alert(1)")))
    assert any("url" in e for e in _errors(lambda d: d["entries"][0]["sources"][0].__setitem__("url", "")))
    assert any("title" in e for e in _errors(lambda d: d["entries"][0]["sources"][0].__setitem__("title", " ")))
    assert any("exactly" in e for e in _errors(lambda d: d["entries"][0]["sources"].append({"title": "x"})))


def test_proved_needs_a_source():
    def m(d): d["entries"][2]["sources"] = []
    assert any("PROVED needs" in e for e in _errors(m))


def test_test_object_rules():
    def no_test(d): d["entries"][1]["test"] = None
    assert any("needs a test" in e for e in _errors(no_test))

    def empty_kill(d): d["entries"][1]["test"]["kill"] = ""
    assert any("test.kill" in e for e in _errors(empty_kill))

    def missing(d): del d["entries"][1]["test"]["null"]
    assert any("test missing null" in e for e in _errors(missing))


def test_unknown_open_issue_and_bad_format():
    assert any("unknown open issue" in e for e in _errors(lambda d: d["entries"][0].__setitem__("openIssues", ["OI-999"])))
    assert any("bad open issue id" in e for e in _errors(lambda d: d["entries"][0].__setitem__("openIssues", ["issue 1"])))


def test_missing_and_unknown_keys():
    def drop(d): del d["entries"][0]["fastestPath"]
    assert any("missing fastestPath" in e for e in _errors(drop))
    assert any("unknown key" in e for e in _errors(lambda d: d["entries"][0].__setitem__("extra", 1)))
    assert any("schema" in e for e in _errors(lambda d: d.__setitem__("schema", 2)))


def test_append_only():
    old = fixture()
    new = copy.deepcopy(old)
    new["entries"][0]["status"] = "accepted"          # status may change
    new["entries"][1]["test"]["result"] = "done"       # result may be filled in
    assert V.check_append_only(old, new) == []
    extra = copy.deepcopy(new)
    extra["entries"].append({**copy.deepcopy(old["entries"][0]), "id": "D-20261209-04"})
    assert V.check_append_only(old, extra) == []
    removed = copy.deepcopy(old)
    del removed["entries"][0]
    assert V.check_append_only(old, removed)
    renamed = copy.deepcopy(old)
    renamed["entries"][0]["title"] = "rewritten"
    assert any("title changed" in e for e in V.check_append_only(old, renamed))
    killed = copy.deepcopy(old)
    killed["entries"][1]["test"]["kill"] = "moved goalposts"
    assert any("test.kill changed" in e for e in V.check_append_only(old, killed))


def test_page_wiring():
    html = (ROOT / "research" / "lab.html").read_text(encoding="utf-8")
    assert html.index('src="lab-discoveries.js"') < html.index('src="lab.js"')
    js = (ROOT / "research" / "lab.js").read_text(encoding="utf-8")
    assert "discoveries/discoveries.json" in js and "Disc.engineHtml" in js and "Disc.ledgerHtml" in js
