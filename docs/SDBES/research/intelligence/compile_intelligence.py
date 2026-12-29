"""Read-only intelligence report compiler: no network, no executions, no admissions."""
import json, re, sys
from collections import Counter
from pathlib import Path

def compile_pilot(p):
    if p["schema"] != "DBE.IntelligencePilot.1" or p["kind"] != "historical_report_reconciliation":
        raise ValueError("unsupported input")
    if p["scientific_status"] != "NOT_ASSESSED" or p["publish"] is not False or p["central_admissions"] != 0 or p["shadow_execution"] is not False:
        raise ValueError("not a read-only pilot")
    s = p["sources"]
    if set(s) != {"q1000", "authentic_human", "pes", "dbe", "amplifier"}:
        raise ValueError("missing or unknown source")
    for v in s.values():
        r = v["ref"]
        if not all(isinstance(r[k], str) and r[k] for k in ("repo", "commit", "path", "blob")) or not all(re.fullmatch("[0-9a-f]{40}", r[k]) for k in ("commit","blob")):
            raise ValueError("unpinned source")
    q, a, pe = s["q1000"], s["authentic_human"], s["pes"]
    decisions = q["local_decisions"]
    if len({d["paper"] for d in decisions}) != len(decisions):
        raise ValueError("duplicate local paper")
    n = Counter(d["action"] for d in decisions)
    if len(decisions) != q["counts"]["scored"] or n["HOLD"] != q["counts"]["hold"] or n["REJECT"] != q["counts"]["reject"]:
        raise ValueError("Q1000 inconsistent receipt")
    if any(sum(a[k].values()) != a["rows"] for k in ("local_status","local_sections","importance","keep_digging")):
        raise ValueError("AH inconsistent catalogue")
    r = pe["local_run"]
    if r["relevantNewRecords"] + r["screenedOut"] != r["newRecords"]:
        raise ValueError("PES inconsistent historical counts")
    if a["central_check"]["scientific_promotion"] is not False or a["central_check"]["hardware_evidence"] != "NONE_FROM_THIS_CHECK":
        raise ValueError("unexpected W23 scope")
    return {"schema":"DBE.IntelligenceReport.1","run_id":p["id"],"as_of":p["as_of"],"kind":p["kind"],"central_admissions":0,"scientific_promotions":0,"coverage":{k:v["coverage"] for k,v in s.items()},"feedback":{k:{"source_ref":v["ref"],"native_receipt":{x:y for x,y in v.items() if x!="ref"},"central_status":"HISTORICAL_READ_ONLY","new_evaluation":False} for k,v in s.items()},"frontier":p["frontier"],"publication_status":"PAUSED","effect":"Reporting reconciliation only; no new science."}

def main():
    print(json.dumps(compile_pilot(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))), indent=2, sort_keys=True))
if __name__ == "__main__":
    main()
