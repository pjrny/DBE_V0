import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "research" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_open_issues_register_valid():
    reg = json.loads((ROOT / "research" / "open_issues.json").read_text(encoding="utf-8"))
    assert _load("validate_open_issues").validate(reg) == []


def test_open_issues_markdown_in_sync():
    reg = json.loads((ROOT / "research" / "open_issues.json").read_text(encoding="utf-8"))
    rendered = _load("render_open_issues").render(reg)
    assert (ROOT / "research" / "OPEN_ISSUES.md").read_text(encoding="utf-8") == rendered
