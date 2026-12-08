# Q=1000 discoveries

Output of the daily DBE discovery pass, shown on the Observatory page
(`research/lab.html`, **Engine** tab, under the DBE and DBE-S cards; a count also sits on the **Q ledger** tab).

This is a working log, not part of the Observatory score. Nothing here changes `claims.json`,
`catalog.json`, `reviews.json`, `open_issues.json`, the paper text or any C level. A "discovery" is a
proposal with an evidence tier, until the owner promotes it.

## Files

| file | purpose |
|---|---|
| `discoveries.json` | machine-readable log. The page reads this file. |
| `YYYY-MM-DD.md` | the full notes for that day's pass (reasoning, searches, dead ends, numbers). One file per day. |
| `README.md` | this file |

## Rules

1. **Append-only.** Add new entries at the end of `entries`. Never delete or renumber an entry, and
   never reuse an id. Ids are `D-YYYYMMDD-nn` (the date of the entry, then a two-digit counter that
   starts at 01 each day).
2. **Status may change; history may not.** `status` can move `proposed` → `accepted` or `killed`.
   Do not rewrite `date`, `title`, `summary_plain`, `test.hypothesis`, `test.null` or `test.kill`
   after the fact. If you learn something new, set `test.result` or add a new entry.
3. **Failures are entries too.** Dead ends, tests that killed their hypothesis and sources that turned
   out to be wrong use `kind: "failure"`.
4. **No invented numbers or citations.** `PROVED` needs at least one source. Every source needs a title and an
   `http(s)://` URL.
5. Set top-level `updated` to the date of the latest change.

## Entry format

```json
{
  "schema": 1,
  "updated": "YYYY-MM-DD",
  "entries": [
    {
      "id": "D-YYYYMMDD-01",
      "date": "YYYY-MM-DD",
      "paper": "DBE | DBE-S | both | general",
      "section": "free text, e.g. Q ledger, exhaust beam, OI-012",
      "kind": "discovery | test | failure | significant-candidate",
      "title": "short title",
      "summary_plain": "1-3 plain-language sentences",
      "detail": "technical detail",
      "evidence_tier": "PROVED | CONDITIONAL | OPEN | SEMANTICALLY UNVERIFIED",
      "test": { "hypothesis": "", "null": "", "kill": "", "result": "" },
      "sources": [ { "title": "", "url": "https://..." } ],
      "openIssues": ["OI-012"],
      "fastestPath": "how it was found, and how fast",
      "status": "proposed | accepted | killed"
    }
  ]
}
```

* `test` is an object (hypothesis, null, kill, result) or `null`. If `kind` is `test` it is required.
  `hypothesis`, `null` and `kill` must be filled in; `result` stays `""` while the test is pending.
* `openIssues` lists ids from `research/open_issues.json` (`OI-nnn`). Unknown ids fail validation.
* `paper` decides where the entry appears:

| `paper` | DBE panel | DBE-S panel | Significant candidates / Failures log |
|---|---|---|---|
| `DBE` | yes | no | only if `kind` is `significant-candidate` or `failure` |
| `DBE-S` | no | yes | same |
| `both` | yes | yes | same |
| `general` | no | no | yes, if `kind` is `significant-candidate` or `failure` |

`general` is for results that matter to the program but belong to neither paper (including
discoveries unrelated to Q=1000).

## Validate

```
python3 research/validate_discoveries.py
python3 research/validate_discoveries.py --base <older copy of discoveries.json>   # also checks append-only
PYTHONPATH=. python3 -m pytest -q tests/test_discoveries.py
```
