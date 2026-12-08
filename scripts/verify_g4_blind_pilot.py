"""Score the locked OI-046 development pilot and verify its published receipt."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
DATA = "docs/SDBES/data/"
RECEIPT = ROOT / DATA / "V9_G4_PILOT_RESULT.json"

# Pins come from the rule/protocol, case/key, and response freezes, respectively.
INPUTS = {
    "rule": ("research/rules/G4-E-QEC-1.0.md", "2bb639ef1c6c174322e6075760b0b699fe46f95e39f9aee4238ce9bc62ca4d86"),
    "protocol": ("docs/SDBES/V9_G4_BLIND_PROTOCOL.md", "7cd64655b30258b3e3d79b56a852f642332c92ecd5baec2f80bb8e36dc739f1e"),
    "packet": (DATA + "V9_G4_BLIND_PACKET.json", "8aca922a5b71ca2eb24738a9acbd13fdd86b6cde77e8dfc4c7460ba03111e615"),
    "key": (DATA + "V9_G4_SAMPLE_KEY.json", "ab151a300990ccd504bf66b25e0985a08fdced9407a13bfb231fe4a73ff37427"),
    "A": (DATA + "V9_G4_READER_A.json", "be27be8710860ffa0c8dcb62ed64f3cd306be155b4451f7ed50fc2a4e3522cdb"),
    "B": (DATA + "V9_G4_READER_B.json", "c4ceb12946001477507633ea12044391715344f771314f006f4485bba851e96d"),
}
LABELS = {
    "g4": ("match", "no_match", "undetermined"),
    "hardware_scaling": ("yes", "no", "unresolved"),
    "evidence": ("analysis", "simulation", "classical_device", "quantum_device", "unspecified"),
    "endpoint": ("memory", "other", "unspecified"),
}
MIN_PERCENT = {"g4": 100, "hardware_scaling": 100, "evidence": 80, "endpoint": 80}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized_bytes(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def by_id(rows, field):
    records = {record[field]: record for record in rows}
    require(len(records) == len(rows), f"Duplicate {field}")
    return records


def score():
    inputs = {}
    for name, (path, digest) in INPUTS.items():
        raw = normalized_bytes(ROOT / path)
        require(sha256(raw).hexdigest() == digest, f"Frozen input differs: {path}")
        if path.endswith(".json"):
            inputs[name] = json.loads(raw)

    packet = by_id(inputs["packet"]["cases"], "case_id")
    key = by_id(inputs["key"]["cases"], "case_id")
    readers = {r: by_id(inputs[r], "id") for r in ("A", "B")}
    require(8 <= len(packet) <= 10, "Packet outside prescribed sample size")
    require(inputs["key"]["packet_sha256"] == INPUTS["packet"][1], "Key identifies another packet")
    require(key.keys() == packet.keys(), "Sealed key has missing or additional cases")
    require(len({row["primary_id"] for row in key.values()}) == len(packet), "Duplicate work in key")

    prerequisite_flags = []
    for reader, responses in readers.items():
        require(responses.keys() == packet.keys(), f"Reader {reader} has missing or additional cases")
        for case_id, response in responses.items():
            require(set(response) == {"id", "reason", *LABELS}, f"Unexpected fields for {reader}/{case_id}")
            require(isinstance(response["reason"], str) and response["reason"].strip(), f"No rationale for {reader}/{case_id}")
            for field, labels in LABELS.items():
                require(response[field] in labels, f"Invalid {field} in {reader}/{case_id}")
            if response["hardware_scaling"] == "yes":
                required = {"g4": "match", "evidence": "quantum_device", "endpoint": "memory"}
                for field, value in required.items():
                    if response[field] != value:
                        prerequisite_flags.append({"case_id": case_id, "reader": reader, "requires": {field: value}})
                # The sealed positives independently identify the sources checked for actual
                # multi-distance, comparable device-memory measurements in this specific sample.
                if key[case_id]["expected_hardware_eligible_control"] is not True:
                    prerequisite_flags.append({"case_id": case_id, "reader": reader,
                                               "requires": "Source review of distances, exposure and comparable conditions"})

    agreement = {}
    disagreements = []
    for field, labels in LABELS.items():
        counts = {r: Counter(row[field] for row in records.values()) for r, records in readers.items()}
        matched = 0
        for case_id in sorted(packet):
            left, right = (readers[r][case_id][field] for r in ("A", "B"))
            if left == right:
                matched += 1
            else:
                disagreements.append({"case_id": case_id, "field": field, "A": left, "B": right})
        agreement[field] = {
            "matched": matched, "total": len(packet), "required_percent": MIN_PERCENT[field],
            "meets_threshold": matched * 100 >= len(packet) * MIN_PERCENT[field],
            "reader_counts": {r: {label: c[label] for label in labels} for r, c in counts.items()},
            "never_selected": [v for v in labels if not (counts["A"][v] or counts["B"][v])],
            "never_selected_by_both_on_same_case": [
                v for v in labels if not any(readers["A"][i][field] == readers["B"][i][field] == v for i in packet)
            ],
        }

    controls = []
    for case_id, row in sorted(key.items()):
        value = row["expected_hardware_eligible_control"]
        if value is None:
            continue
        require(type(value) is bool, f"Invalid sealed control direction for {case_id}")
        expected = "yes" if value else "no"
        observed = {r: responses[case_id]["hardware_scaling"] for r, responses in readers.items()}
        controls.append({"case_id": case_id, "expected": expected, "observed": observed,
                         "both_correct": all(label == expected for label in observed.values())})
    require({c["expected"] for c in controls} == {"yes", "no"}, "Missing positive or negative control")
    passed = all(a["meets_threshold"] for a in agreement.values()) and all(c["both_correct"] for c in controls) and not prerequisite_flags
    return {
        "schema": "SDBES.G4.BlindPilotResult.1", "rule": "G4-E-QEC 1.0", "status": "pass" if passed else "needs_follow_up",
        "freeze_commits": {"rule_and_protocol": "76259a66b9c4ba1c5a3789cf443854d63a8f4954",
                           "packet_and_key": "bb3eda01dec528edbf40953a7dc8cf80b367388c",
                           "both_reader_responses": "56e5b6fb85fd542a95dd4289e302ee0177e8fac3"},
        "frozen_inputs_sha256_lf": {path: digest for path, digest in INPUTS.values()},
        "case_count": len(packet),
        "historical_cards_in_sample": sum(r["frozen_eqec_only_card"] is not None for r in key.values()),
        "matched_on_all_four_fields": len(packet) - len({d["case_id"] for d in disagreements}),
        "agreement": agreement, "disagreements": disagreements, "hardware_controls": controls,
        "hardware_prerequisite_flags": prerequisite_flags,
        "coverage_limits": [
            "The two positive controls showed improved device memory at larger distance. Flat, adverse and mixed device/simulation scaling comparisons remain untested.",
            "The pilot used anonymized focal arms on a purposive development sample. Agreement is not a population error rate or a held-out test of human reliability.",
        ],
        "decision": "Eligible for human review of prospective use." if passed else "Adjudicate discrepancies and repeat the blinded pilot before recommending adoption.",
        "historical_grades": "No regrade is authorized. Review the primary source and obtain authorization before changing a historical card.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the deterministic result after verifying every input")
    args = parser.parse_args()
    result = score()
    raw = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if args.write:
        RECEIPT.write_bytes(raw)
    else:
        require(normalized_bytes(RECEIPT) == raw, "Recorded G4 pilot result differs from frozen inputs")
    print(f"G4 blinded pilot verified: {result['status']} ({result['case_count']} cases)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
