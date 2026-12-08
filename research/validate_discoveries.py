#!/usr/bin/env python3
"""Validate research/discoveries/discoveries.json (schema, ids, enums, sources). Exit 1 on error.

  python3 research/validate_discoveries.py [FILE] [--base OLDFILE]

--base also checks append-only: every id in OLDFILE must still exist, in the same position,
with unchanged date, title, summary_plain and test hypothesis/null/kill (status may change).
No third-party deps.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'research' / 'discoveries' / 'discoveries.json'
OPEN_ISSUES = ROOT / 'research' / 'open_issues.json'

PAPERS = ('DBE', 'DBE-S', 'both', 'general')
KINDS = ('discovery', 'test', 'failure', 'significant-candidate')
TIERS = ('PROVED', 'CONDITIONAL', 'OPEN', 'SEMANTICALLY UNVERIFIED')
STATUSES = ('proposed', 'accepted', 'killed')
TOP_KEYS = {'schema', 'updated', 'entries'}
ENTRY_KEYS = {'id', 'date', 'paper', 'section', 'kind', 'title', 'summary_plain', 'detail', 'evidence_tier',
              'test', 'sources', 'openIssues', 'fastestPath', 'status'}
TEST_KEYS = ('hypothesis', 'null', 'kill', 'result')
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
ID = re.compile(r'D-(\d{8})-(\d{2,})')
OI = re.compile(r'OI-\d{3,}')
URL = re.compile(r'https?://[^\s<>"\']+')


def _is_date(s):
    import datetime
    if not isinstance(s, str) or not DATE.fullmatch(s):
        return False
    try:
        datetime.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def known_issue_ids():
    try:
        reg = json.loads(OPEN_ISSUES.read_text(encoding='utf-8'))
        return {i['id'] for i in reg['issues']}
    except (OSError, ValueError, KeyError):
        return None


def validate(doc, issue_ids=None):
    """Return a list of error strings. issue_ids: set of valid OI ids, or None to skip that check."""
    err = []
    if not isinstance(doc, dict):
        return ['top level must be an object']
    for k in sorted(TOP_KEYS - set(doc)): err.append(f'missing top-level key {k}')
    for k in sorted(set(doc) - TOP_KEYS): err.append(f'unknown top-level key {k}')
    if doc.get('schema') != 1: err.append(f'schema must be 1, got {doc.get("schema")!r}')
    if not _is_date(doc.get('updated')): err.append(f'updated: bad date {doc.get("updated")!r}')
    entries = doc.get('entries')
    if not isinstance(entries, list):
        err.append('entries must be a list')
        return err
    seen = set()
    for n, e in enumerate(entries):
        if not isinstance(e, dict):
            err.append(f'entries[{n}]: must be an object')
            continue
        i = e.get('id', f'entries[{n}]')
        for k in sorted(ENTRY_KEYS - set(e)): err.append(f'{i}: missing {k}')
        for k in sorted(set(e) - ENTRY_KEYS): err.append(f'{i}: unknown key {k}')
        m = ID.fullmatch(str(e.get('id', '')))
        if not m: err.append(f'{i}: bad id (want D-YYYYMMDD-nn)')
        if i in seen: err.append(f'{i}: duplicate id')
        seen.add(i)
        if not _is_date(e.get('date')): err.append(f'{i}: bad date {e.get("date")!r}')
        elif m and m.group(1) != e['date'].replace('-', ''): err.append(f'{i}: id date does not match date {e["date"]}')
        if e.get('paper') not in PAPERS: err.append(f'{i}: paper {e.get("paper")!r}')
        if e.get('kind') not in KINDS: err.append(f'{i}: kind {e.get("kind")!r}')
        if e.get('evidence_tier') not in TIERS: err.append(f'{i}: evidence_tier {e.get("evidence_tier")!r}')
        if e.get('status') not in STATUSES: err.append(f'{i}: status {e.get("status")!r}')
        for k in ('title', 'summary_plain'):
            if not (isinstance(e.get(k), str) and e[k].strip()): err.append(f'{i}: {k} must be a non-empty string')
        for k in ('section', 'detail', 'fastestPath'):
            if not isinstance(e.get(k), str): err.append(f'{i}: {k} must be a string')
        t = e.get('test')
        if t is None:
            if e.get('kind') == 'test': err.append(f'{i}: kind test needs a test object')
        elif not isinstance(t, dict):
            err.append(f'{i}: test must be an object or null')
        else:
            for k in sorted(set(TEST_KEYS) - set(t)): err.append(f'{i}: test missing {k}')
            for k in sorted(set(t) - set(TEST_KEYS)): err.append(f'{i}: test unknown key {k}')
            for k in TEST_KEYS:
                if k in t and not isinstance(t[k], str): err.append(f'{i}: test.{k} must be a string')
            for k in ('hypothesis', 'null', 'kill'):
                if isinstance(t.get(k), str) and not t[k].strip(): err.append(f'{i}: test.{k} is empty')
        src = e.get('sources')
        if not isinstance(src, list):
            err.append(f'{i}: sources must be a list')
        else:
            if e.get('evidence_tier') == 'PROVED' and not src: err.append(f'{i}: PROVED needs at least one source')
            for j, s in enumerate(src):
                if not isinstance(s, dict) or set(s) != {'title', 'url'}:
                    err.append(f'{i}: sources[{j}] must be exactly {{title, url}}')
                    continue
                if not (isinstance(s['title'], str) and s['title'].strip()): err.append(f'{i}: sources[{j}] title empty')
                if not (isinstance(s['url'], str) and URL.fullmatch(s['url'])): err.append(f'{i}: sources[{j}] url must be http(s)://')
        ois = e.get('openIssues')
        if not isinstance(ois, list):
            err.append(f'{i}: openIssues must be a list')
        else:
            for o in ois:
                if not (isinstance(o, str) and OI.fullmatch(o)): err.append(f'{i}: bad open issue id {o!r}')
                elif issue_ids is not None and o not in issue_ids: err.append(f'{i}: unknown open issue {o}')
    return err


def check_append_only(old, new):
    """Return errors if `new` is not an append-only continuation of `old`."""
    err = []
    olds, news = old.get('entries', []), new.get('entries', [])
    if len(news) < len(olds):
        err.append(f'{len(olds) - len(news)} entries removed')
    for n, o in enumerate(olds):
        if n >= len(news) or news[n].get('id') != o.get('id'):
            err.append(f'{o.get("id")}: removed, moved or renumbered')
            continue
        c = news[n]
        for k in ('date', 'title', 'summary_plain', 'paper', 'kind'):
            if c.get(k) != o.get(k): err.append(f'{o["id"]}: {k} changed')
        ot, ct = o.get('test') or {}, c.get('test') or {}
        for k in ('hypothesis', 'null', 'kill'):
            if ct.get(k) != ot.get(k): err.append(f'{o["id"]}: test.{k} changed')
    return err


def main(argv):
    path, base = DEFAULT, None
    args = list(argv)
    if '--base' in args:
        k = args.index('--base')
        base = Path(args[k + 1])
        del args[k:k + 2]
    if args: path = Path(args[0])
    doc = json.loads(path.read_text(encoding='utf-8'))
    errors = validate(doc, known_issue_ids())
    if base is not None:
        errors += check_append_only(json.loads(base.read_text(encoding='utf-8')), doc)
    for x in errors: print('ERROR', x)
    n = len(doc.get('entries', [])) if isinstance(doc, dict) else 0
    print(f'{n} entries, {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
