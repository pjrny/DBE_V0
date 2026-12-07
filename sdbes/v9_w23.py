"""Replay the reviewed, ideal distance-three witness from W23 (arXiv v2, D.4.1)."""
from __future__ import annotations

import argparse
import base64
from collections import Counter
from contextlib import closing
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import sqlite3

from .v9_admission import restore_admission


WORK = "arxiv:2611.18504v2"
RULE = "SDBES.W23.IdealSurface3.1"
LISTING = "A4.SS4.SSS1.p2.1"
LISTING_SHA256 = "cd86d59ce2e50c01b1f2ce46ac7ecc6da58ef29b5346c0c5a1688d53357de4e9"

# Row-major data sites 0..8, X-check ancillas 9..12 and Z-check ancillas
# 13..16. This trace instantiates the reviewed nine-data-site branch of D.4.1.
CX_LAYERS = (
    ((9, 1), (10, 5), (12, 7), (4, 14), (0, 15)),
    ((9, 0), (10, 4), (12, 6), (5, 13), (7, 14), (3, 15)),
    ((9, 4), (10, 8), (11, 2), (1, 13), (3, 14), (5, 16)),
    ((9, 3), (10, 7), (11, 1), (4, 13), (6, 14), (8, 16)),
    ((0, 9), (5, 10), (2, 11), (6, 12)),
)


class _ListingDigest(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.digests = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "div" and (self.depth or attributes.get("id") == LISTING):
            self.depth += 1
        if self.depth and tag == "a":
            href = attributes.get("href", "")
            prefix = "data:text/plain;base64,"
            if href.startswith(prefix):
                code = base64.b64decode(href[len(prefix):], validate=True)
                self.digests.append(sha256(code).hexdigest())

    def handle_endtag(self, tag):
        if self.depth and tag == "div":
            self.depth -= 1


def check_ideal_state(layers=CX_LAYERS):
    """Compare the trace against the CSS parity definition of logical zero."""
    # All qubits start at zero. Four initial ancilla Hadamards give sixteen
    # equal positive amplitudes. CNOTs permute basis vectors without phases.
    amplitudes = Counter()
    for branch in range(16):
        state = branch << 9
        for layer in layers:
            for control, target in layer:
                state ^= ((state >> control) & 1) << target
        amplitudes[state] += 1

    # Four independent Z stabilizers plus a top-row logical Z select the
    # 16 data states of logical zero. Uniform positive amplitudes enforce
    # the X stabilizers. Upper bits zero also checks the terminal ancillas.
    z_constraints = ((1, 2, 4, 5), (3, 4, 6, 7), (0, 3), (5, 8), (0, 1, 2))
    masks = [sum(1 << site for site in support) for support in z_constraints]
    expected = {data: 1 for data in range(512)
                if all((data & mask).bit_count() % 2 == 0 for mask in masks)}
    if len(expected) != 16 or amplitudes != expected:
        raise ValueError("Noiseless circuit output disagrees with the logical-zero reference")
    count = sum(len(layer) for layer in layers)
    if count != 27:
        raise ValueError("CNOT count disagrees with Table 1 native multi-size d=3")
    return {"data_qubits": 9, "ancillas": 8, "input_superposition_terms": 16,
            "output_terms_equal_positive_amplitude": len(expected),
            "terminal_ancillas_all_zero": True, "cnot_gates": count}


def assess(receipt, article):
    if receipt["work_version"] != WORK or sha256(article).hexdigest() != receipt["primary_sha256"]:
        raise ValueError("W23 checker requires the restored arXiv v2 primary artifact")
    parser = _ListingDigest()
    parser.feed(article.decode("utf-8"))
    parser.close()
    if parser.digests != [LISTING_SHA256]:
        raise ValueError("Appendix listing missing or changed; review the witness again")
    result = check_ideal_state()
    return {"schema": "SDBES.CheckedDecision.1", "checker": RULE, "work_version": WORK,
            "primary_sha256": receipt["primary_sha256"], "primary_url": receipt["primary_url"],
            "locators": ["A4.SS4.SSS1", "S2.T1"], "listing_sha256": LISTING_SHA256,
            "decision": "RETAIN_AS_DEVELOPMENT_METHOD",
            "verified_claim": "The native distance-3 preparation yields ideal logical zero with 27 CNOTs.",
            "computational_receipt": result,
            "source_reported_only": ["fault enumeration", "larger distances", "search performance"],
            "hardware_evidence": "NONE_FROM_THIS_CHECK", "scientific_promotion": False,
            "exposure": "DEVELOPMENT"}


def check_admission(path: Path, admission_id: str) -> dict:
    """Restore source bytes, recheck the witness, and retain one decision per work and rule."""
    provenance, article = restore_admission(path, admission_id)
    decision = assess(provenance, article)
    payload = json.dumps(decision, sort_keys=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS checked_decision (work TEXT NOT NULL "
                   "REFERENCES admit_work(work_version), rule TEXT NOT NULL, receipt TEXT NOT NULL, "
                   "PRIMARY KEY(work,rule))")
        db.execute("CREATE TABLE IF NOT EXISTS checked_observation (observation TEXT NOT NULL "
                   "REFERENCES admit_observation(id), work TEXT NOT NULL, rule TEXT NOT NULL, "
                   "PRIMARY KEY(observation,rule), FOREIGN KEY(work,rule) REFERENCES checked_decision(work,rule))")
        db.execute("INSERT OR IGNORE INTO checked_decision VALUES (?,?,?)", (WORK, RULE, payload))
        saved = db.execute("SELECT receipt FROM checked_decision WHERE work=? AND rule=?",
                           (WORK, RULE)).fetchone()
        if saved != (payload,):
            raise ValueError("Stored checked decision disagrees with fresh replay")
        db.execute("INSERT OR IGNORE INTO checked_observation VALUES (?,?,?)", (admission_id, WORK, RULE))
        observed = db.execute("SELECT work FROM checked_observation WHERE observation=? AND rule=?",
                              (admission_id, RULE)).fetchone()
        if observed != (WORK,):
            raise ValueError("Stored decision points to another work")
    return {"admission": provenance, "assessment": decision}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--db", type=Path, required=True)
    cli.add_argument("admission_id")
    args = cli.parse_args()
    print(json.dumps(check_admission(args.db, args.admission_id), indent=2))
