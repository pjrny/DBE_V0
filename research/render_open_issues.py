#!/usr/bin/env python3
"""Render research/open_issues.json -> research/OPEN_ISSUES.md (deterministic). Run after any edit to the register."""
import json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def esc(s): return str(s).replace('|', '\\|').replace('\n', ' ')

def render(reg):
    L = [f'# {reg["title"]}', '',
         f'As of {reg["asOf"]}. Generated from `research/open_issues.json` by `research/render_open_issues.py`; edit the JSON, not this file.', '',
         reg['description'], '',
         f'Page: {reg["sources"]["page"]}  ', f'Studies: `{reg["sources"]["part1"]}`, `{reg["sources"]["part2"]}`', '',
         '## How to update', '']
    L += [f'{n}. {s}' for n, s in enumerate(reg['update_procedure'], 1)]
    iss = reg['issues']
    L += ['', '## Summary', '', '| category | open | total |', '|---|---|---|']
    for c in reg['categories']:
        tot = [i for i in iss if i['category'] == c]
        L.append(f'| {c} | {sum(i["status"] == "open" for i in tot)} | {len(tot)} |')
    L.append(f'| **all** | **{sum(i["status"] == "open" for i in iss)}** | **{len(iss)}** |')
    tc = Counter(i['tier'] for i in iss)
    L += ['', 'Premise-DAG tiers: ' + ', '.join(f'{t} {tc.get(t, 0)}' for t in reg['tiers']) + '.', '']
    for c in reg['categories']:
        grp = [i for i in iss if i['category'] == c]
        if not grp: continue
        L += [f'## {c}', '']
        for i in grp:
            L += [f'### {i["id"]} · {i["title"]}', '',
                  f'*{i["plain"]}*', '',
                  f'- **Status:** {i["status"]} · **Tier:** {i["tier"]} · **Kind:** {i["kind"]} · **Studies:** {", ".join(i["studies"])}' + (f' · **Blueprint:** {i["blueprint"]}' if i.get('blueprint') else ''),
                  f'- **Statement:** {i["statement"]}',
                  f'- **Quantified gap:** {i["gap"]["quantified"]}',
                  f'- **Source:** {i["gap"]["source"]}']
            t = i.get('test')
            if t:
                L += [f'- **Test:** hypothesis: {t["hypothesis"]}; null: {t["null"]}; kill: {t["kill"]}' + (f'; method: {t["note"]}' if t.get('note') else '') + f' ({t.get("thresholds", "")})']
            if i.get('history'):
                L += ['- **History:** ' + '; '.join(f'{h["date"]} {h["change"]}' for h in i['history'])]
            L.append('')
    L += ['## Proposed paper and repo changes (proposed, awaiting approval)', '', '| id | part | change | status | related |', '|---|---|---|---|---|']
    for p in reg['proposed_changes']:
        L.append(f'| {p["id"]} | {p["part"]} | {esc(p["text"])} | {p["status"]} | {", ".join(p["related_issues"])} |')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    reg = json.loads((ROOT / 'research' / 'open_issues.json').read_text(encoding='utf-8'))
    (ROOT / 'research' / 'OPEN_ISSUES.md').write_text(render(reg), encoding='utf-8')
    print('wrote research/OPEN_ISSUES.md')
