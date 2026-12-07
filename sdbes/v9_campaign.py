"""Finite, auditable V9 development campaign over integer polynomials.

This is a development fixture runner, not a general mathematical discovery
system. The selector proposes work; an independent module checks exact
identities. No physical or Observatory evidence state is written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .v9_polynomial_checker import (
    CHECKER_VERSION,
    check_factorization,
    check_identity,
)

SPEC_SCHEMA = "sdbes.v9.factorization.v1"
STATE_SCHEMA = "sdbes.v9.campaign.v1"
EVENT_SCHEMA = "sdbes.v9.campaign-event.v1"
_ID = re.compile(r"^[a-z][a-z0-9_-]{0,63}$")
_ZERO_HASH = "0" * 64
_MAX_SPEC_BYTES = 1_000_000
_MAX_LEDGER_BYTES = 8_000_000


class CampaignError(ValueError):
    """A bounded campaign cannot safely continue."""


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CampaignError(f"DUPLICATE_JSON_KEY:{key}")
        result[key] = value
    return result


def _load_spec(path: Path) -> tuple[dict[str, Any], str]:
    if not path.is_file() or path.stat().st_size > _MAX_SPEC_BYTES:
        raise CampaignError("SOURCE_MISSING_OR_TOO_LARGE")
    raw = path.read_bytes()
    try:
        spec = json.loads(raw, object_pairs_hook=_unique_pairs)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise CampaignError("INVALID_SOURCE_JSON") from exc
    if not isinstance(spec, dict):
        raise CampaignError("INVALID_SOURCE_SHAPE")
    return spec, _sha(raw)


def _id(value: Any) -> bool:
    return isinstance(value, str) and bool(_ID.fullmatch(value))


def _positive(value: Any, maximum: int) -> bool:
    return type(value) is int and 1 <= value <= maximum


def _poly_shape(value: Any) -> bool:
    return (
        isinstance(value, list)
        and 1 <= len(value) <= 13
        and all(type(coefficient) is int and abs(coefficient) <= 1_000_000
                for coefficient in value)
    )


def _factors_shape(value: Any) -> bool:
    return (
        isinstance(value, list)
        and 1 <= len(value) <= 13
        and all(_poly_shape(factor) for factor in value)
    )


def _validate_spec(spec: dict[str, Any], source_hash: str) -> dict[str, Any]:
    """Return a substrate receipt; malformed structure raises CampaignError."""
    if spec.get("schema") != SPEC_SCHEMA:
        raise CampaignError("UNSUPPORTED_SOURCE_SCHEMA")
    source = spec.get("source")
    targets = spec.get("targets")
    lemmas = spec.get("lemmas")
    candidates = spec.get("candidates")
    if not isinstance(source, dict) or source.get("domain") != "Z[x]":
        raise CampaignError("UNSUPPORTED_DOMAIN")
    if not _id(source.get("id")) or not isinstance(source.get("version"), str):
        raise CampaignError("INVALID_SOURCE_IDENTITY")
    assertions = source.get("assertions")
    if not isinstance(assertions, list) or len(assertions) > 64:
        raise CampaignError("INVALID_ASSERTIONS")
    if not isinstance(targets, list) or not 1 <= len(targets) <= 16:
        raise CampaignError("INVALID_TARGETS")
    if not isinstance(lemmas, list) or len(lemmas) > 64:
        raise CampaignError("INVALID_LEMMAS")
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 128:
        raise CampaignError("INVALID_CANDIDATES")

    ids: set[str] = set()
    target_ids: set[str] = set()
    premise_ids: set[str] = set()
    issues: list[dict[str, Any]] = []
    receipts: dict[str, dict[str, Any]] = {}
    for assertion in assertions:
        if not isinstance(assertion, dict) or not _id(assertion.get("id")):
            raise CampaignError("INVALID_ASSERTION_ID")
        key = assertion["id"]
        if key in ids or not _poly_shape(assertion.get("left")) or not _factors_shape(assertion.get("factors")):
            raise CampaignError("INVALID_ASSERTION")
        ids.add(key)
        premise_ids.add(key)
        receipt = check_identity(assertion["left"], assertion["factors"])
        receipts[key] = receipt
        if not receipt["accepted"]:
            issues.append({"id": key, "reason": receipt["reason"], "product": receipt["product"]})

    phases: set[int] = set()
    for target in targets:
        if not isinstance(target, dict) or not _id(target.get("id")):
            raise CampaignError("INVALID_TARGET_ID")
        key = target["id"]
        if key in ids or not _poly_shape(target.get("coefficients")) or type(target.get("phase")) is not int or target["phase"] not in (0, 1):
            raise CampaignError("INVALID_TARGET")
        ids.add(key)
        target_ids.add(key)
        phases.add(target["phase"])
        self_check = check_identity(target["coefficients"], [target["coefficients"]])
        if not self_check["accepted"]:
            raise CampaignError("INVALID_TARGET_POLYNOMIAL")
    if phases != {0, 1}:
        raise CampaignError("TWO_PHASES_REQUIRED")

    for lemma in lemmas:
        if not isinstance(lemma, dict) or not _id(lemma.get("id")):
            raise CampaignError("INVALID_LEMMA_ID")
        key = lemma["id"]
        if key in ids or not _poly_shape(lemma.get("left")) or not _factors_shape(lemma.get("factors")):
            raise CampaignError("INVALID_LEMMA")
        ids.add(key)
        premise_ids.add(key)

    for candidate in candidates:
        if not isinstance(candidate, dict) or not _id(candidate.get("id")):
            raise CampaignError("INVALID_CANDIDATE_ID")
        key = candidate["id"]
        if key in ids or candidate.get("targetId") not in target_ids:
            raise CampaignError("INVALID_CANDIDATE")
        ids.add(key)
        if not _factors_shape(candidate.get("outerFactors")) or not _factors_shape(candidate.get("finalFactors")):
            raise CampaignError("INVALID_CANDIDATE_FACTORS")
        premises = candidate.get("premiseIds")
        if not isinstance(premises, list) or len(premises) > 16 or any(not _id(p) for p in premises) or len(set(premises)) != len(premises) or any(p not in premise_ids for p in premises):
            raise CampaignError("INVALID_CANDIDATE_PREMISES")
        if not _positive(candidate.get("rank"), 1000) or not _positive(candidate.get("workUnits"), 1000):
            raise CampaignError("INVALID_CANDIDATE_COST")

    return {
        "layer": "substrate_integrity",
        "source_id": source["id"],
        "source_version": source["version"],
        "source_sha256": source_hash,
        "domain": "Z[x]",
        "checker_version": CHECKER_VERSION,
        "status": "PASS" if not issues else "FAIL",
        "checked_assertions": len(assertions),
        "checked_targets": len(targets),
        "issues": issues,
        "assertion_receipts": receipts,
        "scope": "Declared identities and structure only; source completeness and physical applicability not established.",
    }


def _write_json(path: Path, value: Any) -> None:
    raw = _canonical(value) + b"\n"
    descriptor, temporary_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def _exclusive(directory: Path) -> Iterator[None]:
    lock = directory / ".campaign.lock"
    with lock.open("a+b") as stream:
        if stream.tell() == 0:
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise CampaignError("CAMPAIGN_LOCKED") from exc
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise CampaignError("CAMPAIGN_LOCKED") from exc
            try:
                yield
            finally:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _append_event(directory: Path, state: dict[str, Any], kind: str, data: dict[str, Any],
                  previous_hash: str, previous_sequence: int) -> None:
    if previous_sequence >= state["budgets"]["events"]:
        raise CampaignError("EVENT_BUDGET_EXHAUSTED")
    body = {
        "schema": EVENT_SCHEMA,
        "sequence": previous_sequence + 1,
        "previous_hash": previous_hash,
        "type": kind,
        "data": data,
        "state": state,
    }
    event = dict(body)
    event["hash"] = _sha(_canonical(body))
    with (directory / "events.jsonl").open("ab") as stream:
        stream.write(_canonical(event) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    _write_json(directory / "checkpoint.json", {
        "schema": STATE_SCHEMA,
        "sequence": event["sequence"],
        "event_hash": event["hash"],
        "state": state,
    })


def _load_campaign(directory: Path) -> tuple[dict[str, Any], dict[str, Any], str, int]:
    ledger = directory / "events.jsonl"
    checkpoint = directory / "checkpoint.json"
    if not ledger.is_file() or not checkpoint.is_file() or ledger.stat().st_size > _MAX_LEDGER_BYTES:
        raise CampaignError("CAMPAIGN_MISSING_OR_TOO_LARGE")
    previous = _ZERO_HASH
    sequence = 0
    last_state: dict[str, Any] | None = None
    events_by_sequence: dict[int, dict[str, Any]] = {}
    try:
        raw_ledger = ledger.read_bytes()
        if not raw_ledger.endswith(b"\n"):
            raise CampaignError("LEDGER_CORRUPT")
        for line in raw_ledger.splitlines():
            event = json.loads(line, object_pairs_hook=_unique_pairs)
            if not isinstance(event, dict):
                raise CampaignError("LEDGER_CORRUPT")
            if event.get("schema") != EVENT_SCHEMA or event.get("sequence") != sequence + 1 or event.get("previous_hash") != previous:
                raise CampaignError("LEDGER_CORRUPT")
            body = {key: value for key, value in event.items() if key != "hash"}
            if event.get("hash") != _sha(_canonical(body)):
                raise CampaignError("LEDGER_CORRUPT")
            sequence += 1
            previous = event["hash"]
            last_state = event["state"]
            events_by_sequence[sequence] = event
        saved = json.loads(checkpoint.read_bytes(), object_pairs_hook=_unique_pairs)
    except (UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise CampaignError("LEDGER_OR_CHECKPOINT_CORRUPT") from exc
    if sequence == 0 or not isinstance(last_state, dict):
        raise CampaignError("LEDGER_EMPTY")
    if not isinstance(saved, dict) or saved.get("schema") != STATE_SCHEMA:
        raise CampaignError("CHECKPOINT_CORRUPT")
    checkpoint_sequence = saved.get("sequence")
    if type(checkpoint_sequence) is not int or checkpoint_sequence not in events_by_sequence:
        raise CampaignError("CHECKPOINT_CORRUPT")
    checkpoint_event = events_by_sequence[checkpoint_sequence]
    if saved.get("event_hash") != checkpoint_event["hash"] or saved.get("state") != checkpoint_event["state"]:
        raise CampaignError("CHECKPOINT_CORRUPT")
    spec_path = Path(last_state["source_path"])
    spec, source_hash = _load_spec(spec_path)
    if source_hash != last_state["source_sha256"]:
        raise CampaignError("SOURCE_CHANGED")
    if checkpoint_sequence < sequence:
        # A complete, hash-checked event is authoritative after an interrupted
        # checkpoint write. Rebuild only its materialized snapshot.
        _write_json(checkpoint, {
            "schema": STATE_SCHEMA,
            "sequence": sequence,
            "event_hash": previous,
            "state": last_state,
        })
    return spec, last_state, previous, sequence


def start_campaign(spec_path: str | Path, output_dir: str | Path, *,
                   policy: str = "adaptive", work_budget: int = 12,
                   check_budget: int = 16, event_budget: int = 64) -> dict[str, Any]:
    if policy not in ("exhaustive", "heuristic", "adaptive"):
        raise CampaignError("INVALID_POLICY")
    if not all(_positive(value, 10_000) for value in (work_budget, check_budget, event_budget)):
        raise CampaignError("INVALID_BUDGET")
    source_path = Path(spec_path).resolve(strict=True)
    spec, source_hash = _load_spec(source_path)
    substrate = _validate_spec(spec, source_hash)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=False)
    _write_json(directory / "substrate_receipt.json", substrate)
    applicability = {
        "layer": "scientific_applicability",
        "status": "NOT_APPLICABLE",
        "scope": "Synthetic polynomial identities over Z[x]",
        "physical_claim_effect": "NONE",
        "source_sha256": source_hash,
    }
    _write_json(directory / "scientific_applicability_receipt.json", applicability)
    if substrate["status"] != "PASS":
        return {"status": "SUBSTRATE_REJECTED", "substrate": substrate}
    state = {
        "schema": STATE_SCHEMA,
        "source_path": str(source_path),
        "source_sha256": source_hash,
        "source_bytes": source_path.stat().st_size,
        "policy": policy,
        "phase": 0,
        "budgets": {"work_units": work_budget, "checks": check_budget, "events": event_budget},
        "costs": {"substrate_checks": substrate["checked_assertions"] + substrate["checked_targets"],
                  "screenings": 0, "work_units": 0, "checks": 0,
                  "failed_work_units": 0, "restored_routes": 0},
        "candidate_status": {candidate["id"]: "PENDING" for candidate in spec["candidates"]},
        "suspensions": {},
        "verified_lemmas": {},
        "verified_targets": {},
        "cancelled": False,
        "scientific_status": "NOT_ASSESSED",
        "retention_status": "PRESERVED",
    }
    with _exclusive(directory):
        _append_event(directory, state, "started", {
            "substrate_receipt_sha256": _sha(_canonical(substrate)),
            "source_sha256": source_hash,
        }, _ZERO_HASH, 0)
    return campaign_status(directory)


def _canonical_polynomial(coefficients: list[int]) -> tuple[int, ...]:
    end = len(coefficients)
    while end > 1 and coefficients[end - 1] == 0:
        end -= 1
    return tuple(coefficients[:end])


def _same_factors(left: list[list[int]], right: list[list[int]]) -> bool:
    return sorted(_canonical_polynomial(factor) for factor in left) == sorted(
        _canonical_polynomial(factor) for factor in right
    )


def _structure(spec: dict[str, Any], candidate: dict[str, Any], target: dict[str, Any]) -> tuple[bool, str]:
    outer = candidate["outerFactors"]
    final = candidate["finalFactors"]
    premises = candidate["premiseIds"]
    assertions = {item["id"]: item for item in spec["source"]["assertions"]}
    lemmas = {item["id"]: item for item in spec["lemmas"]}
    if not premises:
        return (_same_factors(outer, final), "DIRECT" if _same_factors(outer, final) else "MISSING_PREMISES")
    source_ids = [key for key in premises if key in assertions]
    lemma_ids = [key for key in premises if key in lemmas]
    if len(source_ids) != 1:
        return False, "OUTER_SOURCE_REQUIRED"
    source = assertions[source_ids[0]]
    if _canonical_polynomial(source["left"]) != _canonical_polynomial(target["coefficients"]) or not _same_factors(source["factors"], outer):
        return False, "OUTER_SOURCE_MISMATCH"
    expanded = [_canonical_polynomial(factor) for factor in outer]
    for key in lemma_ids:
        lemma = lemmas[key]
        needle = _canonical_polynomial(lemma["left"])
        if needle not in expanded:
            return False, "UNUSED_OR_UNLINKED_LEMMA"
        expanded.remove(needle)
        expanded.extend(_canonical_polynomial(factor) for factor in lemma["factors"])
    if sorted(expanded) != sorted(_canonical_polynomial(factor) for factor in final):
        return False, "PREMISES_DO_NOT_DERIVE_FINAL_FACTORS"
    return True, "DIRECTED_PREMISES"


def _available(spec: dict[str, Any], state: dict[str, Any]) -> list[dict[str, Any]]:
    targets = {target["id"]: target for target in spec["targets"]}
    result = [
        candidate for candidate in spec["candidates"]
        if targets[candidate["targetId"]]["phase"] <= state["phase"]
        and state["candidate_status"][candidate["id"]] in ("PENDING", "RECOVERED")
    ]
    if state["policy"] == "exhaustive":
        return result
    if state["policy"] == "adaptive":
        return sorted(result, key=lambda item: (
            -(1000 if state["candidate_status"][item["id"]] == "RECOVERED" else 0) - item["rank"],
            item["id"],
        ))
    return sorted(result, key=lambda item: (-item["rank"], item["id"]))


def _remaining_checks(spec: dict[str, Any], state: dict[str, Any], candidate: dict[str, Any]) -> int:
    lemma_ids = {lemma["id"] for lemma in spec["lemmas"]}
    return 1 + sum(
        key in lemma_ids and key not in state["verified_lemmas"]
        for key in candidate["premiseIds"]
    )


def step_campaign(output_dir: str | Path) -> dict[str, Any]:
    directory = Path(output_dir)
    with _exclusive(directory):
        spec, state, previous, sequence = _load_campaign(directory)
        if state["cancelled"]:
            return _status(spec, state, directory)
        if sequence >= state["budgets"]["events"]:
            return _status(spec, state, directory)
        candidates = _available(spec, state)
        if state["policy"] != "exhaustive":
            solved = set(state["verified_targets"])
            to_suspend = [item for item in candidates if item["targetId"] in solved
                          and state["candidate_status"][item["id"]] == "PENDING"]
            if to_suspend:
                for item in to_suspend:
                    state["candidate_status"][item["id"]] = "SUSPENDED"
                    state["suspensions"][item["id"]] = {
                        "reason": "TARGET_ALREADY_VERIFIED",
                        "reopen_on": "NEW_TARGET_SHARES_PREMISE",
                    }
                _append_event(directory, state, "suspended", {
                    "candidate_ids": [item["id"] for item in to_suspend],
                    "reason": "TARGET_ALREADY_VERIFIED",
                }, previous, sequence)
                return _status(spec, state, directory)
            candidates = [
                item for item in candidates
                if item["targetId"] not in solved
                or state["candidate_status"][item["id"]] == "RECOVERED"
            ]
        if not candidates:
            return _status(spec, state, directory)
        state["costs"]["screenings"] += len(candidates)
        candidate = candidates[0]
        key = candidate["id"]
        remaining_work = state["budgets"]["work_units"] - state["costs"]["work_units"]
        remaining_checks = state["budgets"]["checks"] - state["costs"]["checks"]
        if candidate["workUnits"] > remaining_work or _remaining_checks(spec, state, candidate) > remaining_checks:
            state["candidate_status"][key] = "SUSPENDED"
            state["suspensions"][key] = {
                "reason": "BUDGET_EXHAUSTED",
                "reopen_on": "NEW_BUDGET",
            }
            _append_event(directory, state, "suspended", {
                "candidate_ids": [key], "reason": "BUDGET_EXHAUSTED",
            }, previous, sequence)
            return _status(spec, state, directory)
        target = next(item for item in spec["targets"] if item["id"] == candidate["targetId"])
        state["costs"]["work_units"] += candidate["workUnits"]
        linked, structural_reason = _structure(spec, candidate, target)
        receipts: list[dict[str, Any]] = []
        accepted = linked
        if linked:
            lemmas = {item["id"]: item for item in spec["lemmas"]}
            for premise_id in candidate["premiseIds"]:
                if premise_id in lemmas and premise_id not in state["verified_lemmas"]:
                    lemma = lemmas[premise_id]
                    receipt = check_identity(lemma["left"], lemma["factors"])
                    state["costs"]["checks"] += 1
                    receipts.append({"premise_id": premise_id, "receipt": receipt})
                    if receipt["accepted"]:
                        state["verified_lemmas"][premise_id] = _sha(_canonical(receipt))
                    else:
                        accepted = False
                        break
            if accepted:
                receipt = check_factorization(target["coefficients"], candidate["finalFactors"])
                state["costs"]["checks"] += 1
                receipts.append({"candidate_id": key, "receipt": receipt})
                accepted = receipt["accepted"]
        state["candidate_status"][key] = "VERIFIED" if accepted else "REJECTED"
        if accepted:
            state["verified_targets"].setdefault(target["id"], key)
        else:
            state["costs"]["failed_work_units"] += candidate["workUnits"]
        _append_event(directory, state, "candidate_checked", {
            "candidate_id": key,
            "target_id": target["id"],
            "accepted": accepted,
            "structure": structural_reason,
            "receipts": receipts,
            "work_units": candidate["workUnits"],
        }, previous, sequence)
        return _status(spec, state, directory)


def reveal_next_phase(output_dir: str | Path) -> dict[str, Any]:
    directory = Path(output_dir)
    with _exclusive(directory):
        spec, state, previous, sequence = _load_campaign(directory)
        if state["phase"] != 0 or state["cancelled"]:
            raise CampaignError("PHASE_NOT_REVEALABLE")
        if sequence >= state["budgets"]["events"]:
            return _status(spec, state, directory)
        state["phase"] = 1
        recovered: list[str] = []
        if state["policy"] == "adaptive":
            target_ids = {target["id"] for target in spec["targets"] if target["phase"] == 1}
            incoming_premises = {
                premise for candidate in spec["candidates"]
                if candidate["targetId"] in target_ids
                for premise in candidate["premiseIds"]
            }
            for candidate in spec["candidates"]:
                key = candidate["id"]
                if state["candidate_status"][key] != "SUSPENDED":
                    continue
                suspension = state["suspensions"].get(key, {})
                if suspension.get("reopen_on") == "NEW_TARGET_SHARES_PREMISE" and incoming_premises.intersection(candidate["premiseIds"]):
                    state["candidate_status"][key] = "RECOVERED"
                    recovered.append(key)
            state["costs"]["restored_routes"] += len(recovered)
        _append_event(directory, state, "phase_revealed", {
            "phase": 1,
            "recovered_candidate_ids": recovered,
            "trigger": "NEW_TARGET",
        }, previous, sequence)
        return _status(spec, state, directory)


def cancel_campaign(output_dir: str | Path) -> dict[str, Any]:
    directory = Path(output_dir)
    with _exclusive(directory):
        spec, state, previous, sequence = _load_campaign(directory)
        if not state["cancelled"]:
            state["cancelled"] = True
            _append_event(directory, state, "cancelled", {"reason": "USER_REQUEST"}, previous, sequence)
        return _status(spec, state, directory)


def _status(spec: dict[str, Any], state: dict[str, Any], directory: Path) -> dict[str, Any]:
    released = [target["id"] for target in spec["targets"] if target["phase"] <= state["phase"]]
    missing = [key for key in released if key not in state["verified_targets"]]
    pending = _available(spec, state)
    if state["cancelled"]:
        work_status = "CANCELLED"
    elif state["phase"] == 1 and not missing:
        work_status = "COMPLETE"
    elif not missing and state["phase"] == 0:
        work_status = "AWAITING_TARGET"
    elif pending:
        work_status = "RUNNABLE"
    else:
        work_status = "INCOMPLETE"
    files = ("substrate_receipt.json", "scientific_applicability_receipt.json",
             "events.jsonl", "checkpoint.json", ".campaign.lock")
    retained_bytes = sum((directory / name).stat().st_size for name in files if (directory / name).exists())
    ledger_bytes = (directory / "events.jsonl").stat().st_size
    checkpoint_bytes = (directory / "checkpoint.json").stat().st_size
    event_count = (directory / "events.jsonl").read_bytes().count(b"\n")
    if event_count >= state["budgets"]["events"] and (state["phase"] == 0 or missing) and not state["cancelled"]:
        work_status = "INCOMPLETE"
    target_outcomes: dict[str, str] = {}
    for target in spec["targets"]:
        target_id = target["id"]
        routes = [state["candidate_status"][candidate["id"]] for candidate in spec["candidates"]
                  if candidate["targetId"] == target_id]
        if target_id in state["verified_targets"]:
            target_outcomes[target_id] = "A"
        elif target["phase"] <= state["phase"] and all(route == "REJECTED" for route in routes):
            target_outcomes[target_id] = "C"
        else:
            target_outcomes[target_id] = "X"
    outcome_counts = {category: sum(value == category for value in target_outcomes.values())
                      for category in ("A", "B", "C", "X")}
    return {
        "work_status": work_status,
        "scientific_status": state["scientific_status"],
        "retention_status": state["retention_status"],
        "phase": state["phase"],
        "policy": state["policy"],
        "source_sha256": state["source_sha256"],
        "source_bytes": state["source_bytes"],
        "verified_targets": state["verified_targets"],
        "outcome_contract": "SDBES.V9.FiniteRoutePilot.1",
        "target_outcomes": target_outcomes,
        "outcome_counts": outcome_counts,
        "outcome_scope": "A retained verified; B valid but lost (impossible in this preserving runner); C all declared routes rejected; X unresolved or unreleased.",
        "verified_lemmas": sorted(state["verified_lemmas"]),
        "missing_released_targets": missing,
        "candidate_status": state["candidate_status"],
        "costs": state["costs"],
        "total_checker_calls": state["costs"]["substrate_checks"] + state["costs"]["checks"],
        "budgets": state["budgets"],
        "retained_bytes": retained_bytes,
        "ledger_bytes": ledger_bytes,
        "checkpoint_bytes": checkpoint_bytes,
        "event_count": event_count,
        "verification_scope": "Exact identities over Z[x] only; no physical claim assessed.",
    }


def campaign_status(output_dir: str | Path) -> dict[str, Any]:
    directory = Path(output_dir)
    with _exclusive(directory):
        spec, state, _, _ = _load_campaign(directory)
        return _status(spec, state, directory)


def run_demo(spec_path: str | Path, output_dir: str | Path, *, policy: str,
             work_budget: int = 12, check_budget: int = 16,
             event_budget: int = 64) -> dict[str, Any]:
    started = time.perf_counter()
    result = start_campaign(spec_path, output_dir, policy=policy,
                            work_budget=work_budget, check_budget=check_budget,
                            event_budget=event_budget)
    if result.get("status") == "SUBSTRATE_REJECTED":
        return result
    directory = Path(output_dir)
    with _exclusive(directory):
        spec, _, _, _ = _load_campaign(directory)
    phase_zero_targets = {target["id"] for target in spec["targets"] if target["phase"] == 0}
    phase_zero_actions = sum(candidate["targetId"] in phase_zero_targets
                             for candidate in spec["candidates"])
    cap = len(spec["candidates"]) * 3 + 3
    for _ in range(phase_zero_actions):
        before = campaign_status(directory)
        if before["event_count"] >= event_budget or before["work_status"] == "CANCELLED":
            break
        after = step_campaign(directory)
        if after["event_count"] == before["event_count"]:
            break
    before_reveal = campaign_status(directory)
    if before_reveal["phase"] == 0 and before_reveal["event_count"] < event_budget:
        reveal_next_phase(directory)
    for _ in range(cap):
        before = campaign_status(directory)
        if before["work_status"] in ("INCOMPLETE", "CANCELLED"):
            break
        after = step_campaign(directory)
        if after["candidate_status"] == before["candidate_status"]:
            break
    result = campaign_status(directory)
    result["phase_one_release_after_actions"] = phase_zero_actions
    result["measured_wall_seconds"] = time.perf_counter() - started
    return result


def compare_policies(spec_path: str | Path, output_dir: str | Path, *,
                     work_budget: int = 12, check_budget: int = 16,
                     event_budget: int = 64) -> dict[str, Any]:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=False)
    results = {
        policy: run_demo(spec_path, directory / policy, policy=policy,
                         work_budget=work_budget, check_budget=check_budget,
                         event_budget=event_budget)
        for policy in ("exhaustive", "heuristic", "adaptive")
    }
    comparison = {
        "schema": "sdbes.v9.development-comparison.v1",
        "fixture": str(Path(spec_path).resolve()),
        "phase_one_release_rule": "After one phase-zero action slot per declared phase-zero candidate, unless the event budget stops the run.",
        "policies": results,
        "limits": "One synthetic mathematical family; no generalization or physical applicability claim.",
    }
    _write_json(directory / "comparison.json", comparison)
    return comparison


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("start")
    start.add_argument("spec")
    start.add_argument("output")
    start.add_argument("--policy", choices=("exhaustive", "heuristic", "adaptive"), default="adaptive")
    compare = sub.add_parser("compare")
    compare.add_argument("spec")
    compare.add_argument("output")
    for command in (start, compare):
        command.add_argument("--work-budget", type=int, default=12)
        command.add_argument("--check-budget", type=int, default=16)
        command.add_argument("--event-budget", type=int, default=64)
    for name in ("step", "reveal", "status", "cancel"):
        action = sub.add_parser(name)
        action.add_argument("output")
    args = parser.parse_args()
    try:
        if args.command == "start":
            result = start_campaign(args.spec, args.output, policy=args.policy,
                                    work_budget=args.work_budget, check_budget=args.check_budget,
                                    event_budget=args.event_budget)
        elif args.command == "compare":
            result = compare_policies(args.spec, args.output,
                                      work_budget=args.work_budget, check_budget=args.check_budget,
                                      event_budget=args.event_budget)
        elif args.command == "step":
            result = step_campaign(args.output)
        elif args.command == "reveal":
            result = reveal_next_phase(args.output)
        elif args.command == "cancel":
            result = cancel_campaign(args.output)
        else:
            result = campaign_status(args.output)
    except (CampaignError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 1 if result.get("status") == "SUBSTRATE_REJECTED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
