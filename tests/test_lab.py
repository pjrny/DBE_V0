"""Static checks for the observatory lab page (research/lab.html + lab-explorer.js + lab.js)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"


def test_lab_loads_explorer_before_lab_js():
    html = (RESEARCH / "lab.html").read_text(encoding="utf-8")
    assert html.index('src="lab-explorer.js"') < html.index('src="lab.js"')
    assert "fonts.googleapis.com" not in html


def test_no_hardcoded_month_or_week_window():
    js = (RESEARCH / "lab.js").read_text(encoding="utf-8")
    assert not re.search(r'startsWith\("20\d\d-\d\d"\)', js)
    assert 'p.role === "week"' not in js


def test_explorer_fields_exist_in_data():
    """Raw catalog keys the explorer reads must exist on at least one paper."""
    cat = json.loads((RESEARCH / "catalog.json").read_text(encoding="utf-8"))
    keys = {k for p in cat["papers"] for k in p}
    for k in ("fields", "claimIds", "bindAction", "role", "foundational", "importance", "confidence",
              "popularity", "date", "year", "oaStatus", "sourceTier", "pillarId", "pillarEffect", "tags", "source"):
        assert k in keys, k
    assert cat["runs"] and all("paperIds" in r and "startedAt" in r for r in cat["runs"])
