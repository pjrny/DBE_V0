"""Bounded known-solution R4 replay with durable certificate and cost receipts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sqlite3
import time
import tracemalloc
from pathlib import Path

from . import v9_reconstruction_checkers as checkers


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def process_counters():
    """OS-reported process I/O transfers and lifetime peak resident memory."""
    if platform.system() == "Windows":
        import ctypes
        from ctypes import wintypes

        class MemoryCounters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD),
                        ("peak_working_set", ctypes.c_size_t), ("remaining", ctypes.c_size_t * 7)]

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        handle = wintypes.HANDLE(kernel.GetCurrentProcess())
        memory = MemoryCounters()
        memory.cb = ctypes.sizeof(memory)
        io = (ctypes.c_ulonglong * 6)()
        if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.GetProcessIoCounters(handle, ctypes.byref(io)):
            raise ctypes.WinError(ctypes.get_last_error())
        return {"read_bytes": io[3], "written_bytes": io[4], "peak_resident_bytes": memory.peak_working_set}
    if platform.system() == "Linux":
        io = dict(line.split(": ", 1) for line in Path("/proc/self/io").read_text().splitlines())
        status = Path("/proc/self/status").read_text().splitlines()
        peak_kib = next(int(line.split()[1]) for line in status if line.startswith("VmHWM:"))
        return {"read_bytes": int(io["rchar"]), "written_bytes": int(io["wchar"]),
                "peak_resident_bytes": 1024 * peak_kib}
    return None


def _unique_ids(records, maximum):
    if not isinstance(records, list) or not 1 <= len(records) <= maximum:
        raise ValueError("invalid bounded record count")
    ids = [record["id"] for record in records]
    if any(not isinstance(i, str) or len(i) > 80 or not i.isascii() or
           not i.replace("-", "_").isidentifier() for i in ids) or len(ids) != len(set(ids)):
        raise ValueError("invalid or duplicate id")


def plan(spec, checker_pin):
    if spec["schema"] != "SDBES.V9.Reconstruction.1" or spec["exposure"] != "SYNTHETIC_DEVELOPMENT":
        raise ValueError("unsupported reconstruction contract")
    _unique_ids(spec["routes"], 32)
    _unique_ids(spec["revisions"], 16)
    premises = {}
    tasks = []
    for revision in spec["revisions"]:
        premises.update(revision["set"])
        for mode in ("incremental", "full"):
            for route in spec["routes"]:
                _, required, _ = checkers.CHECKERS[route["family"]]
                inputs = {key: premises.get(key) for key in required}
                key = digest(encode([checker_pin, route, inputs]))
                tasks.append((revision["id"], mode, route, inputs, key))
    return tasks


def open_store(database, source, checker_pin):
    connection = sqlite3.connect(database, timeout=10, isolation_level=None)
    try:
        connection.execute("PRAGMA max_page_count=512")
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("CREATE TABLE IF NOT EXISTS pack (id INTEGER PRIMARY KEY CHECK (id=1), "
                           "source BLOB NOT NULL, checker_pin TEXT NOT NULL, tip TEXT NOT NULL)")
        connection.execute("CREATE TABLE IF NOT EXISTS attempts (seq INTEGER PRIMARY KEY, "
                           "body BLOB NOT NULL, checksum TEXT NOT NULL)")
        row = connection.execute("SELECT source, checker_pin, tip FROM pack WHERE id=1").fetchone()
        if row is None:
            connection.execute("INSERT INTO pack VALUES (1, ?, ?, '')", (source, checker_pin))
        elif row[:2] != (source, checker_pin):
            raise ValueError("source or checker changed since checkpoint")
        connection.commit()
        return connection, row
    except BaseException:
        connection.close()
        raise


def restore(connection, tasks):
    tip = ""
    verified = {}
    records = []
    bytes_read = 0
    for seq, body, checksum in connection.execute("SELECT seq, body, checksum FROM attempts ORDER BY seq"):
        if seq != len(records) or seq >= len(tasks) or digest(tip.encode() + body) != checksum:
            raise ValueError("checkpoint chain mismatch")
        revision, mode, route, _, key = tasks[seq]
        record = json.loads(body)
        if (revision, mode, route["id"], key) != (
                record["revision"], record["mode"], record["route"], record["key"]):
            raise ValueError("checkpoint task mismatch")
        if record["reused_from"] is not None:
            previous = verified.get(key)
            if mode != "incremental" or previous != (record["reused_from"], record["receipt"]):
                raise ValueError("invalid reuse receipt")
        elif mode == "incremental":
            verified[key] = (seq, record["receipt"])
        tip = checksum
        records.append(record)
        bytes_read += len(body)
    if connection.execute("SELECT tip FROM pack WHERE id=1").fetchone()[0] != tip:
        raise ValueError("checkpoint tail missing")
    return records, verified, tip, bytes_read


def decisions(records, routes):
    """OR of valid witnesses per family, AND of the two required families."""
    families = {}
    for family in sorted({route["family"] for route in routes}):
        ids = {route["id"] for route in routes if route["family"] == family}
        proofs = sorted(rid for rid in ids if records[rid]["status"] == "VERIFIED")
        unknown = any(records[rid]["status"] in {"OUT_OF_SCOPE", "UNRESOLVED"} for rid in ids)
        status = "VERIFIED" if proofs else ("UNRESOLVED" if unknown else "NO_DECLARED_WITNESS")
        families[family] = {"status": status, "verified_routes": proofs}
    joint = all(value["status"] == "VERIFIED" for value in families.values())
    return {"families": families, "joint": "VERIFIED" if joint else "UNRESOLVED"}


def compare(records, spec):
    per_revision = {}
    for revision in spec["revisions"]:
        runs = {}
        for mode in ("incremental", "full"):
            runs[mode] = {r["route"]: r["receipt"] for r in records
                          if r["mode"] == mode and r["revision"] == revision["id"]}
        if len(runs["full"]) != len(spec["routes"]):
            break
        if runs["incremental"] != runs["full"]:
            raise ValueError("incremental/full checker receipts disagree")
        per_revision[revision["id"]] = decisions(runs["full"], spec["routes"])
    return per_revision


def advance(source_path, database, *, check_budget, wall_budget_s=30, storage_budget=2_097_152):
    """Resume at the first unfinished task with an explicit cumulative check grant."""
    if type(check_budget) is not int or not 0 <= check_budget <= 1024:
        raise ValueError("check budget must be between 0 and 1024")
    if isinstance(wall_budget_s, bool) or not math.isfinite(wall_budget_s) or not 0 < wall_budget_s <= 300:
        raise ValueError("wall budget must be in (0, 300] seconds")
    if type(storage_budget) is not int or not 1 <= storage_budget <= 2_097_152:
        raise ValueError("protected payload budget must be between 1 byte and 2 MiB")
    if source_path.stat().st_size > 32768:
        raise ValueError("source exceeds 32 KiB")
    start = time.perf_counter()
    cpu = time.process_time()
    source = source_path.read_bytes()
    if len(source) > storage_budget:
        raise ValueError("storage budget below source size")
    spec = json.loads(source)
    checker_bytes = Path(checkers.__file__).read_bytes()
    runner_bytes = Path(__file__).read_bytes()
    checker_pin = digest(checker_bytes)
    runner_pin = digest(runner_bytes)
    contract_pin = digest(encode([runner_pin, checker_pin]))
    tasks = plan(spec, contract_pin)
    connection, old_pack = open_store(database, source, contract_pin)
    written = len(source) if old_pack is None else 0
    try:
        connection.execute("BEGIN IMMEDIATE")
        records, cache, tip, read = restore(connection, tasks)
        protected_bytes = len(source) + read
        restored = len(records)
        spent = sum(r["reused_from"] is None for r in records)
        state = "COMPLETE"
        for revision, mode, route, inputs, key in tasks[restored:]:
            if time.perf_counter() - start >= wall_budget_s:
                state = "WALL_BUDGET_EXHAUSTED"
                break
            # Guarantee room for the protected result before spending a check. IDs, hash
            # and checker reasons have fixed bounds. The source stays in the protected store.
            if protected_bytes + 1024 > storage_budget:
                state = "STORAGE_BUDGET_EXHAUSTED"
                break
            previous = cache.get(key) if mode == "incremental" else None
            if previous is None:
                if spent >= check_budget:
                    state = "CHECK_BUDGET_EXHAUSTED"
                    break
                receipt = checkers.check(route["family"], inputs, route)
                origin = None
                spent += 1
            else:
                origin, receipt = previous
            seq = len(records)
            record = {"revision": revision, "mode": mode, "route": route["id"], "key": key,
                      "receipt": receipt, "reused_from": origin}
            body = encode(record)
            if len(body) > 1024:
                raise ValueError("certificate exceeded reserved space")
            tip = digest(tip.encode() + body)
            connection.execute("INSERT INTO attempts VALUES (?, ?, ?)", (seq, body, tip))
            connection.execute("UPDATE pack SET tip=? WHERE id=1", (tip,))
            if mode == "incremental" and origin is None:
                cache[key] = (seq, receipt)
            records.append(record)
            written += len(body)
            protected_bytes += len(body)
        summaries = compare(records, spec)
        connection.commit()
        page_size = connection.execute("PRAGMA page_size").fetchone()[0]
        db_cap = page_size * connection.execute("PRAGMA max_page_count").fetchone()[0]
    finally:
        connection.close()
    resources = {
        "wall_seconds": time.perf_counter() - start, "process_cpu_seconds": time.process_time() - cpu,
        "source_checker_and_payload_bytes_read": len(source) + len(checker_bytes) + len(runner_bytes) + read
        + (len(source) if old_pack is not None else 0),
        "source_and_receipt_payload_bytes_written": written,
        "sqlite_database_bytes_retained": database.stat().st_size, "sqlite_main_file_limit_bytes": db_cap,
        "queue_length_at_entry": len(tasks) - restored, "receipt_rows_restored": restored,
    }
    return {"state": state, "case_count": len(tasks), "finished": len(records),
            "cumulative_checker_calls": spent, "check_budget": check_budget, "wall_budget_s": wall_budget_s,
            "storage_budget_bytes": storage_budget,
            "tip": tip, "source_sha256": digest(source), "checker_sha256": checker_pin, "runner_sha256": runner_pin,
            "verified_revision_parity": summaries, "resources": resources,
            "mode_counts": {mode: {
                "calls": sum(r["mode"] == mode and r["reused_from"] is None for r in records),
                "cache_hits": sum(r["mode"] == mode and r["reused_from"] is not None for r in records),
                "rejected_checks": sum(r["mode"] == mode and r["reused_from"] is None
                                       and r["receipt"]["status"] == "REJECTED" for r in records),
            } for mode in ("incremental", "full")}}


def benchmark(source, output):
    output.mkdir(parents=True, exist_ok=False)
    database = output / "reconstruction.sqlite3"
    slices = []
    wall_start, cpu_start = time.perf_counter(), time.process_time()
    counters_start = process_counters()
    tracemalloc.start()
    try:
        for grant in (3, 20, 1024):
            # Each call reopens the durable store and checks every prior protected receipt.
            result = advance(source, database, check_budget=grant)
            slices.append({key: result[key] for key in ("check_budget", "wall_budget_s", "state",
                                                       "finished", "cumulative_checker_calls", "resources")})
        restored = advance(source, database, check_budget=1024)
        if result["state"] != "COMPLETE" or restored["tip"] != result["tip"]:
            raise ValueError("final restore failed")
        slices.append({key: restored[key] for key in slices[0]})
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    counters_end = process_counters()
    report = {
        "schema": "SDBES.V9.ReconstructionReceipt.1", "exposure": "SYNTHETIC_DEVELOPMENT",
        "python": platform.python_version(), "platform": platform.system(),
        "result": {key: result[key] for key in ("state", "tip", "source_sha256", "checker_sha256", "runner_sha256",
                                                "case_count", "mode_counts", "verified_revision_parity")},
        "slices": slices,
        "campaign_cost": {
            "wall_seconds": time.perf_counter() - wall_start,
            "process_cpu_seconds": time.process_time() - cpu_start, "peak_python_allocation_bytes": peak,
            "source_checker_and_payload_bytes_read": sum(s["resources"]["source_checker_and_payload_bytes_read"]
                                                         for s in slices),
            "source_and_receipt_payload_bytes_written": sum(s["resources"]["source_and_receipt_payload_bytes_written"]
                                                           for s in slices),
            "peak_retained_database_bytes": max(s["resources"]["sqlite_database_bytes_retained"] for s in slices),
            "maximum_queue_length": max(s["resources"]["queue_length_at_entry"] for s in slices),
            "runtime_generated_candidates": 0, "runtime_network_requests": 0, "runtime_api_cost_usd": 0,
            "runtime_owner_review_seconds": 0, "runtime_owner_review_budget_seconds": 0,
            "os_process_io_and_memory": {
                "read_transfer_bytes": counters_end["read_bytes"] - counters_start["read_bytes"],
                "write_transfer_bytes": counters_end["written_bytes"] - counters_start["written_bytes"],
                "lifetime_peak_resident_bytes": counters_end["peak_resident_bytes"],
            } if counters_start is not None and counters_end is not None else None,
        },
        "measurement_scope": "Single-process automated development replay, including restore and parity checks. "
        "Logical I/O counts fixture, checker and certificate payloads. OS counters on Windows/Linux count process "
        "I/O transfers (including journal traffic) and lifetime peak resident memory. Physical disk writes, "
        "report export and pre-run fixture design/review are outside these measures. "
        "A transaction interrupted before commit must be repeated; a crashed process cannot report its elapsed cost.",
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    runner = commands.add_parser("benchmark", help="run bounded slices and verify a final cold restore")
    runner.add_argument("source", type=Path)
    runner.add_argument("output", type=Path)
    step = commands.add_parser("advance", help="continue a checkpoint under a cumulative call limit")
    step.add_argument("source", type=Path)
    step.add_argument("database", type=Path)
    step.add_argument("--check-budget", type=int, required=True)
    step.add_argument("--wall-budget-s", type=float, default=30)
    step.add_argument("--storage-budget", type=int, default=2097152)
    args = parser.parse_args()
    if args.command == "benchmark":
        result = benchmark(args.source, args.output)
    else:
        result = advance(args.source, args.database, check_budget=args.check_budget,
                         wall_budget_s=args.wall_budget_s, storage_budget=args.storage_budget)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
