"""AC6-AC10: approval gate and state machine, engine output unchanged, tamper-evident audit trail,
no secrets anywhere, downloads. Offline; no API key; storage in a temporary folder."""

import hashlib
import io
import json
import sqlite3
import zipfile

import pytest
from s3_ui import audit, export, run_store, sensitive
from s3_ui import review as rv

FAKE_KEY = "sk-FAKEtestKEY0123456789abcdefABCDEF"
FAKE_AGENT = "Fake Person fake.person@example.org"


def _service(run_id="UNP-1c7a5f6b"):
    return rv.ReviewService(run_store.load_demo(run_id), runtime="382dd147")


def _decide_all(svc, decision="approve", reviewer="Analyst A"):
    for q in svc.run.questions:
        note = "" if decision == "approve" else "Needs a second look."
        svc.save_decision(q["question_id"], decision, note, reviewer, rv.has_candidates(q))


def _folder_hashes(folder):
    return {
        str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


# AC6: approval conditions and state machine


def test_new_run_is_draft_and_cannot_be_decided():
    svc = _service()
    assert svc.report_status().state == "draft"
    for decision in rv.DECISIONS:
        with pytest.raises(rv.ReviewError):
            svc.decide_report(decision, "Analyst A", "note", True)
    assert svc.store.report_decisions(svc.scope) == []


@pytest.mark.parametrize(
    "decision,note,reviewer,ack,expected",
    [
        (None, "", "A", True, "Choose a decision"),
        ("reject", "", "A", True, "Notes are required for Reject"),
        ("further_investigation", "  ", "A", True, "Notes are required for Further"),
        ("approve", "", "", True, "Enter the reviewer name"),
        ("approve", "", "A", False, "candidate evidence was not authorized"),
        ("approve", "", "a@b.example.com", True, "credential, e-mail address"),
    ],
)
def test_question_decision_validation(decision, note, reviewer, ack, expected):
    svc = _service()  # Q_NET_001 has unauthorized candidates
    with pytest.raises(rv.ReviewError) as exc:
        svc.save_decision("Q_NET_001", decision, note, reviewer, ack)
    assert any(expected in p for p in exc.value.problems), exc.value.problems
    assert svc.store.decision_history(svc.scope) == []


def test_approve_needs_every_question_approved_and_the_statement():
    svc = _service()
    qs = [q["question_id"] for q in svc.run.questions]
    for q in qs[:-1]:
        svc.save_decision(q, "approve", "", "A", True)
    assert svc.report_status().state == "in_review"
    assert svc.allowed_report_decisions()["approve"]  # one question undecided
    with pytest.raises(rv.ReviewError):
        svc.decide_report("approve", "A", "", True)
    svc.save_decision(qs[-1], "further_investigation", "Segment detail missing.", "A", True)
    blocked = svc.allowed_report_decisions()
    assert blocked["approve"] and not blocked["further_investigation"] and not blocked["reject"]
    with pytest.raises(rv.ReviewError, match="Every question must be approved"):
        svc.decide_report("approve", "A", "", True)
    svc.save_decision(qs[-1], "approve", "", "A", True)
    with pytest.raises(rv.ReviewError, match="Confirm the approval statement"):
        svc.decide_report("approve", "A", "", False)
    with pytest.raises(rv.ReviewError, match="reviewer name"):
        svc.decide_report("approve", " ", "", True)
    svc.decide_report("approve", "A", "", True)
    assert svc.report_status().state == "approved"


def test_reject_and_further_need_all_decided_and_a_note():
    svc = _service()
    _decide_all(svc, "approve")
    with pytest.raises(rv.ReviewError, match="Notes are required"):
        svc.decide_report("reject", "A", "", False)
    svc.decide_report("further_investigation", "A", "Ask for the segment note.", False)
    assert svc.report_status().state == "further_investigation"


def test_decided_report_cannot_be_decided_again():
    svc = _service()
    _decide_all(svc)
    svc.decide_report("approve", "A", "", True)
    with pytest.raises(rv.ReviewError, match="already decided"):
        svc.decide_report("reject", "B", "Disagree.", False)


def test_changing_a_question_decision_supersedes_the_report_and_keeps_history():
    svc = _service()
    _decide_all(svc)
    first = svc.decide_report("approve", "A", "", True)
    row = svc.save_decision("Q_OCF_001", "reject", "Wrong period.", "B", False)
    assert row["superseded_report_decision"]["id"] == first["id"]
    status = svc.report_status()
    assert status.state == "in_review" and status.current is None
    assert [r["id"] for r in status.superseded] == [first["id"]]
    assert len(svc.store.decision_history(svc.scope, "Q_OCF_001")) == 2
    assert svc.decisions()["Q_OCF_001"]["decision"] == "reject"
    events = [e["event"] for e in svc.audit.events()]
    assert events[-2:] == ["question.decision_saved", "report.decision_superseded"]
    # a returned report re-enters review the same way
    svc.decide_report("reject", "B", "Period mismatch.", False)
    assert svc.report_status().state == "rejected"
    svc.save_decision("Q_OCF_001", "approve", "", "B", False)
    assert svc.report_status().state == "in_review"
    svc.decide_report("approve", "B", "", True)
    assert svc.report_status().state == "approved"
    assert len(svc.store.report_decisions(svc.scope)) == 3


def test_decisions_on_a_different_report_version_block_the_gate():
    svc = _service()
    _decide_all(svc)
    svc.run.report_sha256 = "0" * 64  # the saved report changed after the decisions
    cond = {c.label: c for c in svc.conditions()}
    assert not cond["Decisions were made on this exact saved report"].ok
    assert all(svc.allowed_report_decisions().values())


def test_tables_are_append_only():
    svc = _service()
    _decide_all(svc)
    svc.add_note("Q_NET_001", "question", "agree", "Fine.", "A")  # triggers fire per row
    db = sqlite3.connect(svc.store.path)
    for sql in (
        "UPDATE decisions SET decision='reject'",
        "DELETE FROM decisions",
        "DELETE FROM audit_anchors",
        "UPDATE notes SET text='x'",
    ):
        with pytest.raises(sqlite3.DatabaseError, match="append-only"):
            db.execute(sql)
    db.close()


def test_notes_are_stored_apart_and_validated():
    svc = _service()
    with pytest.raises(rv.ReviewError):
        svc.add_note("Q_NET_001", "question", "disagree", "", "A")
    with pytest.raises(rv.ReviewError):
        svc.add_note("Q_NET_001", "not-a-target", "agree", "x", "A")
    targets = rv.note_targets(svc.run, "Q_NET_001")
    assert any(t.startswith("candidate:") for t in targets)
    note = svc.add_note("Q_NET_001", "question", "follow_up", "Check the tax note.", "A")
    assert svc.store.notes(svc.scope, "Q_NET_001")[0]["id"] == note["id"]
    assert svc.audit.events()[-1]["event"] == "note.added"


# AC7: engine output is never modified


def test_review_flow_leaves_saved_output_unchanged(tmp_path):
    folder = run_store.DEMO_DIR / "VZ-bb9bd377"
    before = _folder_hashes(folder)
    svc = _service("VZ-bb9bd377")
    _decide_all(svc)
    svc.add_note("Q_NET_001", "explanation:1", "disagree", "Basis is consolidated.", "A")
    svc.decide_report("approve", "A", "", True)
    export.markdown_report(svc)
    export.ai_json(svc)
    export.review_package(svc)
    svc.save_decision("Q_NET_001", "reject", "Accounting basis mismatch (BC-61).", "A", False)
    assert _folder_hashes(folder) == before
    assert not svc.store.path.is_relative_to(run_store.DEMO_DIR)
    assert not svc.audit.path.is_relative_to(run_store.DEMO_DIR)


# AC8: complete, tamper-evident audit trail


def _flow(svc):
    _decide_all(svc)
    svc.add_note("Q_NET_001", "question", "agree", "Fine.", "A")
    svc.decide_report("approve", "A", "", True)
    svc.save_decision("Q_CA_001", "further_investigation", "Check cash.", "B", False)
    svc.record("report.downloaded", actor="B", kind="markdown", file="x.md")


def test_every_action_is_an_event():
    svc = _service()
    _flow(svc)
    events = [e["event"] for e in svc.audit.events()]
    n = len(svc.run.questions)
    assert events == (
        ["question.decision_saved"] * n
        + ["note.added", "report.decision_saved", "question.decision_saved"]
        + ["report.decision_superseded", "report.downloaded"]
    )
    assert svc.audit.verify() == (True, [])
    first = svc.audit.events()[0]
    assert first["prev_hash"] == audit.GENESIS and first["identity_verified"] is False
    assert first["runtime"] == "382dd147" and first["details"]["note_sha256"] is None


def _tamper(path, change):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join(change(lines)), encoding="utf-8", newline="")


@pytest.mark.parametrize(
    "change",
    [
        lambda ls: ls[:2] + [ls[2].replace('"Analyst A"', '"Mallory"')] + ls[3:],
        lambda ls: ls[:3] + ls[4:],  # delete a middle event
        lambda ls: ls[:-1],  # delete the newest event
        lambda ls: [ls[1], ls[0]] + ls[2:],  # reorder
        lambda ls: ls + [ls[-1]],  # replay an event
    ],
    ids=["edit", "delete-middle", "truncate", "reorder", "replay"],
)
def test_tampering_fails_verification_and_blocks_appends(change):
    svc = _service()
    _flow(svc)
    _tamper(svc.audit.path, change)
    ok, problems = svc.audit.verify()
    assert not ok and problems
    with pytest.raises(audit.AuditError):
        svc.record("report.downloaded", actor="A", kind="markdown")


def test_audit_never_stores_note_text_or_secrets():
    svc = _service()
    svc.save_decision("Q_OCF_001", "reject", "Confidential reasoning text.", "A", False)
    raw = svc.audit.path.read_text(encoding="utf-8")
    assert "Confidential reasoning text." not in raw
    assert hashlib.sha256(b"Confidential reasoning text.").hexdigest() in raw
    with pytest.raises(audit.AuditError):
        svc.record("report.downloaded", actor="A", token=FAKE_KEY)


# AC9: no API key or SEC contact details in the trail, the store, the package or the page


def test_no_secrets_anywhere(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", FAKE_KEY)
    monkeypatch.setenv("SEC_USER_AGENT", FAKE_AGENT)
    svc = _service("MDLZ-da2f8ed9")
    for bad in (FAKE_KEY, FAKE_AGENT, "api_key=abcdefgh123", "C:\\Users\\someone\\x"):
        with pytest.raises(rv.ReviewError):
            svc.add_note("Q_NET_001", "question", "agree", f"see {bad}", "A")
        with pytest.raises(rv.ReviewError):
            svc.save_decision("Q_NET_001", "reject", f"see {bad}", "A", False)
    _decide_all(svc)
    svc.decide_report("approve", "A", "", True)
    _name, pkg = export.review_package(svc)
    blobs = {"audit": svc.audit.path.read_bytes(), "markdown": export.markdown_report(svc)[1]}
    for suffix in ("", "-wal"):
        path = svc.store.path.with_name(svc.store.path.name + suffix)
        if path.is_file():
            blobs[path.name] = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(pkg)) as zf:
        blobs |= {f"package/{n}": zf.read(n) for n in zf.namelist()}
    for name, data in blobs.items():
        text = data.decode("utf-8", errors="replace")
        assert FAKE_KEY not in text and "fake.person@example.org" not in text, name
        assert sensitive.scan(name, data) == [], name


# AC10: downloads


def test_unreviewed_markdown_and_unchanged_json():
    svc = _service()
    name, md = export.markdown_report(svc)
    assert name.endswith("-report-UNREVIEWED.md")
    assert md.decode("utf-8").startswith(f"> **{export.UNREVIEWED_LINE}**")
    original = (svc.run.folder / "composer/investigation-report.md").read_bytes()
    assert md.endswith(original)
    jname, js = export.ai_json(svc)
    assert jname.endswith(".ai.json")
    assert js == (svc.run.folder / "composer/investigation-report.json").read_bytes()
    with pytest.raises(ValueError):
        export.review_package(svc)


def test_review_package_is_complete_and_matches_the_freeze():
    svc = _service()
    _flow(svc)  # ends superseded: package unavailable, markdown UNREVIEWED again
    assert export.markdown_report(svc)[0].endswith("UNREVIEWED.md")
    with pytest.raises(ValueError):
        export.review_package(svc)
    svc.save_decision("Q_CA_001", "approve", "", "B", False)
    svc.decide_report("approve", "B", "", True)
    name, pkg = export.review_package(svc, run_store.demo_entry(svc.run_id))
    assert name == "UNP-1c7a5f6b-review-package-APPROVED.zip"
    with zipfile.ZipFile(io.BytesIO(pkg)) as zf:
        names = set(zf.namelist())
        manifest = json.loads(zf.read("manifest.json"))
        review = json.loads(zf.read("review/review.json"))
        for fname, digest in manifest["files"].items():
            assert hashlib.sha256(zf.read(fname)).hexdigest() == digest, fname
        md = zf.read("UNP-1c7a5f6b-report-APPROVED.md").decode("utf-8")
        ai = zf.read("ai/UNP-1c7a5f6b-investigation-report.ai.json")
    assert names == {
        "manifest.json",
        "UNP-1c7a5f6b-report-APPROVED.md",
        "ai/UNP-1c7a5f6b-investigation-report.ai.json",
        "review/review.json",
        "review/audit-trail.jsonl",
    }
    assert "UNREVIEWED" not in md.split("---")[0] and "**Approved**" in md
    assert ai == (svc.run.folder / "composer/investigation-report.json").read_bytes()
    freeze = json.loads(
        (
            run_store.APP.parent
            / "docs/S3-simplified-mvp/experiments/v1.2-period-retrieval-integration"
            / "freeze.json"
        ).read_text(encoding="utf-8")
    )
    fp = manifest["runtime_fingerprint"]
    assert fp["frozen_runtime"] == freeze["runtime_tree_sha256"] == fp["computed_runtime"]
    assert fp["matches_freeze"] is True and fp["files_checked"] == 76
    assert manifest["report_sha256"] == svc.run.report_sha256
    assert manifest["produced_by_runtime"].startswith("1c7a5f6b")
    assert review["report_state"] == "approved" and review["audit_verification"]["ok"]
    assert len(review["report_decisions_history"]) == 2  # the superseded one is kept
    assert len(review["question_decisions_history"]) == len(svc.run.questions) + 2
