"""Screen the frozen OI-046 catalog and review index, retaining upstream verdicts."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sdbes.corpus_reconcile import inspect_catalog_bytes


PIN = "d012c0b6af180e72d7691c80250bd7070203d52d"
BUDGET = 4
COLOR = re.compile(r"\bcolou?r[\s‐‑‒–—-]+codes?\b", re.I)
PINNED_URL = f"https://github.com/pjrny/DBE_V0/blob/{PIN}/"
PAIR = (
    ("3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16", "2026-10-07", "2610.06059"),
    ("5c5c5673579eebde90aef0ca50084dac1f6b63f9", "2026-10-20", "2610.26785"),
)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def unique(rows, limit):
    selected = []
    seen = set()
    for row in rows:
        if row["work_id"] not in seen:
            seen.add(row["work_id"])
            selected.append(row)
        if len(selected) == limit:
            break
    return selected


def directed(rows):
    # rows arrive in the exact chronological order used by the fixed policy.
    by_gate = {gate: sorted((r for r in rows if r["g4"] == gate),
                            key=lambda r: r["term_priority"]) for gate in ("pass", "fail")}
    selected = []
    seen = set()
    for i in range(BUDGET):
        gate = ("pass", "fail")[i % 2]
        for row in by_gate[gate]:
            if row["work_id"] not in seen:
                selected.append(row)
                seen.add(row["work_id"])
                break
    return selected


def matched_pair(repo, cards, arm_work_ids):
    """Read the original dated artifacts; compare their observations with the final frozen index."""
    samples = []
    for commit, date, work_id in PAIR:
        path = f"research/reviews/{date}/{work_id}.md"
        paths = ["research/OBSERVATORY_PROMPT.md", "research/claims.json", path]
        listing = git(repo, "ls-tree", commit, *paths).decode().splitlines()
        blobs = {}
        for line in listing:
            meta, filename = line.split("\t", 1)
            blobs[filename] = meta.split()[2]
        raw = git(repo, "show", f"{commit}:{path}").decode("utf-8")
        fields = dict(re.findall(r"^([A-Z]+):\s*(.+)$", raw, re.M))
        gate = re.search(r"\bG4\s*=\s*(pass|fail)\b", fields["GATES"], re.I)
        if not gate:
            raise ValueError(f"No G4 verdict in {commit}:{path}")
        observed = {"g4": gate[1].lower(), "action": fields["ACTION"].strip(), "score": fields["SCORE"].strip()}
        matches = [c for c in cards if c["paperId"] == work_id and c["date"] == date]
        if len(matches) != 1:
            raise ValueError(f"Frozen index has {len(matches)} matches for {date}/{work_id}")
        index = matches[0]
        indexed = {"g4": index["gates"]["G4"], "action": index["action"], "score": index["score"]}
        samples.append({"work_id": work_id, "original_commit": commit, "date": date,
                        "original_review_path": path, "original_review_blob": blobs[path],
                        "original_review_url": f"https://github.com/pjrny/DBE_V0/blob/{commit}/{path}",
                        "source_versions_in_original_card": sorted(set(re.findall(re.escape(work_id) + r"v\d+", fields["MATH"]))),
                        "rule_blobs": {p: blobs[p] for p in paths[:2]}, "original": observed,
                        "frozen_index_card_id": index["id"], "frozen_index": indexed,
                        "original_equals_frozen_index": observed == indexed,
                        "selected_in_a_routing_arm": work_id in arm_work_ids})
    return {"selection": "Separately nominated investigation pair after development exposure; zero routing performance credit.",
            "original_rule_blobs_identical": samples[0]["rule_blobs"] == samples[1]["rule_blobs"],
            "opposite_recorded_g4": samples[0]["original"]["g4"] != samples[1]["original"]["g4"],
            "same_recorded_action_and_score": all(samples[0]["original"][key] == samples[1]["original"][key]
                                                  for key in ("action", "score")),
            "cards": samples}


def run(repo):
    start = time.perf_counter()
    raw_catalog = git(repo, "show", f"{PIN}:research/catalog.json")
    raw_reviews = git(repo, "show", f"{PIN}:research/reviews.json")
    raw_register = git(repo, "show", f"{PIN}:research/open_issues.json")
    paths = set(git(repo, "ls-tree", "-r", "--name-only", PIN, "research/reviews").decode().splitlines())
    rows = inspect_catalog_bytes(raw_catalog)
    cards = json.loads(raw_reviews)["cards"]
    by_name = {}
    for record in rows:
        for name in (record["paper"]["id"], *record["aliases"]):
            if name in by_name and by_name[name] is not record:
                raise ValueError(f"Conflicting catalog alias {name}")
            by_name[name] = record
    cohort = []
    aliases = {}
    duplicate_cards = []
    ids_to_work = {}
    for card in cards:
        if card["bind"] != ["E-QEC"]:
            continue
        record = by_name[card["paperId"]]
        paper = record["paper"]
        external = sorted({f"arxiv:{x['id']}" for x in record["arxiv"]}
                          | {f"doi:{x['doi']}" for x in record["dois"]})
        if not external or any(ids_to_work.setdefault(k, paper["id"]) != paper["id"] for k in external):
            raise ValueError("Unresolved or colliding external work identities")
        for alias in record["aliases"]:
            aliases[alias] = paper["id"]
        if card.get("duplicateOf"):
            duplicate_cards.append({"index_id": card["id"], "earlier_card": "research/" + card["duplicateOf"],
                                    "work_id": paper["id"]})
        path = f"research/reviews/{card['date']}/{card['paperId']}.md"
        priority = 0 if COLOR.search(paper["title"]) else (1 if COLOR.search(paper.get("coreIdea") or "") else 2)
        cohort.append({"review_id": card["id"], "review_date": card["date"], "work_id": paper["id"],
                       "identifiers": external, "title": paper["title"], "g4": card["gates"]["G4"],
                       "action": card["action"], "review_version_as_recorded": card.get("version"),
                       "catalog_arxiv_versions": sorted({i["version"] for i in record["versions"]}),
                       "review_card": path if path in paths else None, "indexed_duplicate_of": card.get("duplicateOf"),
                       "term_priority": priority})
    cohort.sort(key=lambda r: (r["review_date"], r["review_id"]))
    if len({r["review_id"] for r in cohort}) != len(cohort):
        raise ValueError("Duplicate review index ID")
    if any(r["g4"] not in ("pass", "fail") for r in cohort):
        raise ValueError("Unexpected platform verdict")
    started = time.perf_counter()
    fixed = unique(cohort, BUDGET)
    fixed_s = time.perf_counter() - started
    started = time.perf_counter()
    targeted = directed(cohort)
    directed_s = time.perf_counter() - started

    def result(selected):
        return {"selected_works": len(selected), "g4": dict(Counter(r["g4"] for r in selected)),
                "color_term_works": sum(r["term_priority"] < 2 for r in selected),
                "review_ids": [r["review_id"] for r in selected]}

    selected_ids = {r["review_id"] for r in fixed + targeted}
    register = next(r for r in json.loads(raw_register)["issues"] if r["id"] == "OI-046")
    quantified = register["gap"]["quantified"]
    reported = re.fullmatch(r"G4 (\d+) pass / (\d+) fail among (\d+) E-QEC cards", quantified)
    counts = Counter(r["g4"] for r in cohort)
    register_status = bool(reported and tuple(map(int, reported.groups())) == (counts["pass"], counts["fail"], len(cohort)))
    pair = matched_pair(repo, cards, {r["work_id"] for r in fixed + targeted})
    return {
        "schema": "SDBES.OI046.Screen.1", "physics_commit": PIN, "source_url_prefix": PINNED_URL,
        "inputs": {name: {"sha256": sha256(raw).hexdigest(), "bytes": len(raw)}
                   for name, raw in (("research/reviews.json", raw_reviews), ("research/catalog.json", raw_catalog),
                                     ("research/open_issues.json", raw_register))},
        "protocol": {"cohort": "Published index cards bound exclusively to E-QEC. Markdown history is linked separately.",
                     "work_unit": "One distinct catalog work for detailed review; aliases and repeated versions share the unit.",
                     "max_detailed_works_per_policy": BUDGET, "same_input_cards_per_policy": len(cohort),
                     "fixed": "Chronological by card date then ID, taking the first four distinct works.",
                     "directed": "Alternate recorded G4 pass/fail starting with pass. Within each verdict prefer "
                                 "a color/colour-code term in title, then in catalog coreIdea, then no term. "
                                 "Break ties by the same chronology. Never repeat a work.",
                     "term_priority": {"0": "title", "1": "coreIdea only", "2": "no match"},
                     "exposure": "Development. The motivating Shutty/Garner cases and platform hypothesis were known "
                                 "before the routing rule. G4 outcomes are routing inputs. No held-out effect estimate."},
        "census": {"all_indexed_cards": len(cards), "all_catalog_records": len(rows),
                   "register_count_check": {"frozen_text": quantified, "agrees_with_screen": register_status},
                   "eqec_only_indexed_cards": len(cohort), "eqec_only_distinct_work_ids": len({r["work_id"] for r in cohort}),
                   "g4": dict(Counter(r["g4"] for r in cohort)), "action": dict(Counter(r["action"] for r in cohort)),
                   "color_terms": {gate: dict(Counter(str(r["term_priority"]) for r in cohort if r["g4"] == gate))
                                   for gate in ("pass", "fail")},
                   "review_version_unspecified": sum(r["review_version_as_recorded"] is None for r in cohort),
                   "catalog_aliases": aliases, "index_cards_linked_to_earlier_markdown": duplicate_cards},
        "policies": {"fixed_chronological": result(fixed), "directed": result(targeted)},
        "overlap_work_ids": sorted({r["work_id"] for r in fixed} & {r["work_id"] for r in targeted}),
        "selected_card_details": [r for r in cohort if r["review_id"] in selected_ids],
        "supplemental_historical_pair": pair,
        "limits": "A term can refer to a comparator or a simulation. Opposite verdicts can follow a legitimate "
                  "change of scope or measured endpoint. Neither a hit nor a miss adjudicates consistency. "
                  "No claim grades or policy changes follow automatically.",
        "diagnostic_seconds": {"whole_screen": time.perf_counter() - start,
                               "fixed_selection_only": fixed_s, "directed_selection_only": directed_s},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT,
                        help="Git repository containing the pinned physics snapshot and two dated review commits")
    parser.add_argument("--output", type=Path, help="Write the JSON screen; default is standard output")
    parser.add_argument("--verify", type=Path, help="Compare a recorded result, ignoring elapsed time")
    args = parser.parse_args()
    result = run(args.repo)
    if args.verify:
        expected = json.loads(args.verify.read_bytes())
        if {k: v for k, v in result.items() if k != "diagnostic_seconds"} != {
                k: v for k, v in expected.items() if k != "diagnostic_seconds"}:
            raise SystemExit("Recorded OI-046 screen differs from replay")
        print("OI-046 screen reproduced")
    if args.output:
        with args.output.open("w", encoding="utf-8", newline="\n") as out:
            out.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    elif not args.verify:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
