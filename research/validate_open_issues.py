#!/usr/bin/env python3
"""Validate research/open_issues.json (schema, ids, enums, links). Exit 1 on error. No third-party deps."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'research' / 'open_issues.json'

def validate(reg):
    err = []
    cats, tiers, kinds, stats = set(reg['categories']), set(reg['tiers']), set(reg['kinds']), set(reg['statuses'])
    ids = set()
    for it in reg['issues']:
        i = it.get('id', '?')
        if not re.fullmatch(r'OI-\d{3,}', str(i)): err.append(f'{i}: bad id')
        if i in ids: err.append(f'{i}: duplicate id')
        ids.add(i)
        for k in ('title', 'category', 'kind', 'status', 'tier', 'plain', 'statement', 'gap', 'studies', 'first_seen', 'updated', 'history'):
            if k not in it: err.append(f'{i}: missing {k}')
        if it.get('category') not in cats: err.append(f'{i}: category {it.get("category")!r}')
        if it.get('tier') not in tiers: err.append(f'{i}: tier {it.get("tier")!r}')
        if it.get('kind') not in kinds: err.append(f'{i}: kind {it.get("kind")!r}')
        if it.get('status') not in stats: err.append(f'{i}: status {it.get("status")!r}')
        g = it.get('gap') or {}
        if not g.get('quantified') or not g.get('source'): err.append(f'{i}: gap needs quantified and source')
        t = it.get('test')
        if t is not None:
            for k in ('hypothesis', 'null', 'kill'):
                if not t.get(k): err.append(f'{i}: test missing {k}')
        for d in (it.get('first_seen'), it.get('updated')):
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(d)): err.append(f'{i}: bad date {d!r}')
        if it.get('status') in ('closed', 'superseded') and not it.get('history'): err.append(f'{i}: closed without history')
    seen = set()
    for pc in reg['proposed_changes']:
        if pc['id'] in seen: err.append(f'{pc["id"]}: duplicate')
        seen.add(pc['id'])
        for r in pc.get('related_issues', []):
            if r not in ids: err.append(f'{pc["id"]}: unknown issue {r}')
        if not pc.get('status'): err.append(f'{pc["id"]}: no status')
    return err

if __name__ == '__main__':
    reg = json.loads(REG.read_text(encoding='utf-8'))
    e = validate(reg)
    for x in e: print('ERROR', x)
    print(f'{len(reg["issues"])} issues, {len(reg["proposed_changes"])} proposed changes, {len(e)} errors')
    sys.exit(1 if e else 0)
