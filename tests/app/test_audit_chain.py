"""V1.0.2 tamper-evident audit trail (hash chain): detection of edits, deletions, reordering,
changed hashes and tail truncation; concurrent writers (threads and processes); persistence;
the admin verify-audit command; and verification of existing (pre-V1.0.2) audit records."""

import json
import os
import shutil
import subprocess
import sys
import threading

import pytest
from s3_ui import admin, audit, run_store
from s3_ui import review as rv

ROOT = run_store.APP.parent
HISTORIC = ROOT / "docs/S3-simplified-mvp/experiments/m4-live-orcl"


def _log(tmp_path, anchors=True) -> audit.AuditLog:
    return audit.AuditLog(
        "_ops",
        tmp_path / "audit" / "ops",
        anchors=rv.ReviewStore(tmp_path / "reviews.sqlite") if anchors else None,
        stream="ops/operations",
        filename="_operations.jsonl",
    )


def _filled(tmp_path, n=5) -> audit.AuditLog:
    log = _log(tmp_path)
    for i in range(n):
        log.append("test.event", actor="tester", details={"i": i, "outcome": "ok"})
    return log


def _lines(log):
    return log.path.read_text(encoding="utf-8").splitlines()


def _write(log, lines):
    log.path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_unmodified_chain_verifies_with_deterministic_sha256(tmp_path):
    log = _filled(tmp_path)
    assert log.verify() == (True, [])
    events = log.events()
    assert events[0]["prev_hash"] == audit.GENESIS
    for prev, cur in zip(events, events[1:], strict=False):
        assert cur["prev_hash"] == prev["hash"]  # each hash covers the previous one
    first = dict(events[0])
    assert audit.event_hash(first) == audit.event_hash(dict(reversed(first.items())))
    assert len(first["hash"]) == 64


def test_modified_record_is_detected(tmp_path):
    log = _filled(tmp_path)
    lines = _lines(log)
    record = json.loads(lines[2])
    record["details"]["outcome"] = "tampered"
    lines[2] = json.dumps(record, sort_keys=True)
    _write(log, lines)
    ok, problems = log.verify()
    assert not ok and problems[0] == "Event 3: content does not match its hash."


def test_deleted_intermediate_record_is_detected(tmp_path):
    log = _filled(tmp_path)
    lines = _lines(log)
    del lines[1]
    _write(log, lines)
    ok, problems = log.verify()
    assert not ok and problems[0].startswith("Event 2:")


def test_reordered_records_are_detected(tmp_path):
    log = _filled(tmp_path)
    lines = _lines(log)
    lines[1], lines[3] = lines[3], lines[1]
    _write(log, lines)
    ok, problems = log.verify()
    assert not ok and problems[0].startswith("Event 2:")


def test_modified_stored_hash_is_detected(tmp_path):
    log = _filled(tmp_path)
    lines = _lines(log)
    record = json.loads(lines[1])
    record["hash"] = "f" * 64
    lines[1] = json.dumps(record, sort_keys=True)
    _write(log, lines)
    ok, problems = log.verify()
    assert not ok and problems[0] == "Event 2: content does not match its hash."
    assert "Event 3: link to the previous event is broken." in problems


def test_tail_truncation_is_detected_by_the_anchor_but_not_without_it(tmp_path):
    log = _filled(tmp_path)
    _write(log, _lines(log)[:-1])
    ok, problems = log.verify()
    assert not ok and "removed from the end" in problems[0]
    plain = _filled(tmp_path / "plain")
    plain.anchors = None
    _write(plain, _lines(plain)[:-1])
    assert plain.verify()[0]  # documented limit: no anchor, no truncation evidence


def test_appending_to_a_broken_chain_is_refused(tmp_path):
    log = _filled(tmp_path)
    _write(log, _lines(log)[1:])
    with pytest.raises(audit.AuditError, match="failed verification"):
        log.append("test.event", details={"outcome": "ok"})


def test_concurrent_thread_writes_keep_one_valid_chain(tmp_path):
    log = _log(tmp_path)

    def work(n):
        for i in range(15):
            log.append("thread.event", actor=f"t{n}", details={"i": i, "outcome": "ok"})

    threads = [threading.Thread(target=work, args=(n,)) for n in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert log.verify() == (True, [])
    assert [e["seq"] for e in log.events()] == list(range(1, 91))


WRITER = """
import sys
from pathlib import Path
from s3_ui import audit, review
base = Path(sys.argv[1])
log = audit.AuditLog("_ops", base / "audit" / "ops",
                     anchors=review.ReviewStore(base / "reviews.sqlite"),
                     stream="ops/operations", filename="_operations.jsonl")
for i in range(20):
    log.append("process.event", actor=sys.argv[2], details={"i": i, "outcome": "ok"})
"""


def test_concurrent_process_writes_keep_one_valid_chain(tmp_path):
    env = {**os.environ, "PYTHONPATH": str(run_store.APP)}
    procs = [
        subprocess.Popen([sys.executable, "-c", WRITER, str(tmp_path), f"p{n}"], env=env)
        for n in range(4)
    ]
    assert all(p.wait(timeout=180) == 0 for p in procs)
    log = _log(tmp_path)
    assert log.verify() == (True, [])
    assert len(log.events()) == 80
    assert {e["actor"] for e in log.events()} == {"p0", "p1", "p2", "p3"}


def test_records_persist_and_continue_after_a_restart(tmp_path):
    _filled(tmp_path, 3)
    again = _log(tmp_path)  # new process: new objects over the same files (Azure Files /data)
    assert again.verify()[0]
    again.append("after.restart", details={"outcome": "ok"})
    assert again.verify()[0] and again.events()[-1]["seq"] == 4


def test_admin_verify_audit_reports_the_first_inconsistency(tmp_path, capsys):
    var = rv.var_dir()
    good = _filled(var)
    assert admin.main(["verify-audit"]) == 0
    assert "All audit chains verified." in capsys.readouterr().out
    lines = _lines(good)
    del lines[2]
    _write(good, lines)
    assert admin.main(["verify-audit"]) == 1
    out = capsys.readouterr().out
    assert "FIRST INCONSISTENCY: " in out and "Event 3:" in out
    assert "_operations.jsonl" in out.split("FIRST INCONSISTENCY: ")[1]


def test_audit_refuses_secrets(tmp_path):
    log = _log(tmp_path)
    with pytest.raises(audit.AuditError, match="sensitive"):
        log.append("x", details={"key": "sk-proj-" + "a" * 40})


def test_existing_pre_v102_audit_records_still_verify(tmp_path):
    """Historic records from the M4 Live experiment, copied (the originals are not touched)."""
    copy = tmp_path / "m4"
    shutil.copytree(HISTORIC / "var", copy / "var")
    results = admin.verify_all(copy / "var")
    assert results and all(r["ok"] for r in results), results
    for name in ("attempt1/live-operations-audit.jsonl", "attempt2/review-audit.jsonl"):
        first = json.loads(
            (HISTORIC / "evidence" / name).read_text(encoding="utf-8").split("\n")[0]
        )
        log = audit.AuditLog(first["run_id"], HISTORIC / "evidence" / name.split("/")[0],
                             filename=name.split("/")[1])  # fmt: skip
        assert log.verify()[0], name
