#!/usr/bin/env python3
"""Profile/gradient beam: density peaking alpha_n 0.45 (NOMINAL, Kovari 2014 Table 5 fit) -> 0.9 (OURS illustrative),
everything else baseline (A 3, 11.8 T, H 1, div 9.2). Exhaustive R scan. Output gradient_beam.json"""
import json, os
from dataclasses import replace
import beams_stack as bs
os7, ql = bs.os7, bs.ql
res = {}
for an in (0.45, 0.9):
    n = f'B_an{an}'
    os7.CASES[n] = replace(ql.NOMINAL, name=n, alpha_n=an)
    d = bs.minR(3.0, 11.8, 1.0, n, os7.ALL, dict(div=9.2))
    res[str(an)] = None if d is None else d
json.dump(res, open(os.path.join(bs.HERE, 'gradient_beam.json'), 'w'), indent=1)
print({k: (v or {}).get('R') for k, v in res.items()})
