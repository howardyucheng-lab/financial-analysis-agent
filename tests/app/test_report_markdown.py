"""V1.0 Markdown report: the same Direct Answers as the Investigation page, figures and sources,
authorized explanations, evidence assessment, review decisions and notes, approval status and
audit information; the original AI report as an unchanged appendix; AI JSON unchanged."""

import io
import zipfile

import pytest
from s3_ui import answer as ans
from s3_ui import export, run_store
from s3_ui import review as rv
from s3_ui.decision_trace import load_record

RUN_IDS = [e["run_id"] for e in run_store.load_catalog()]


def _service(run_id):
    return rv.ReviewService(run_store.load_demo(run_id), runtime="382dd147")


def _md(svc):
    return export.markdown_report(svc)[1].decode("utf-8")


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


@pytest.mark.parametrize("run_id", RUN_IDS)
def test_report_carries_the_page_direct_answers_and_the_saved_evidence(run_id):
    svc = _service(run_id)
    md = _md(svc)
    run = svc.run
    for q in run.questions:
        a = ans.build(q, run.fiscal, run.company, load_record(run.folder, q["question_id"]))
        assert f"## {run.questions.index(q) + 1}. {q['question_id']}" in md
        for line in a.lead + a.notes:  # identical text to the page: same function
            assert line in md, (q["question_id"], line)
        for m in a.missing:
            assert f"**{m.requirement}** {m.text}" in md
        for u in a.unverified:
            assert f"- {u}" in md
        for f in q["verified_findings"]:
            assert (f.get("source_urls") or [""])[0] in md
        for e in q["authorized_explanations"]:
            assert _cell(e["claim"]["claim"]) in md
            for s in e["sources"]:
                assert run.link_for(s["id"]) in md
        for r in q["requirements"]:
            assert _cell(r["description"]) in md
    assert "# Limitations" in md and "# Audit information" in md
    assert "hash chain verified (tamper-evident, not tamper-proof)" in md


@pytest.mark.parametrize("run_id", RUN_IDS)
def test_original_ai_report_and_json_stay_byte_identical(run_id):
    svc = _service(run_id)
    name, data = export.markdown_report(svc)
    original = (svc.run.folder / "composer/investigation-report.md").read_bytes()
    assert data.endswith(export.APPENDIX.encode("utf-8") + original)
    assert data.decode("utf-8").startswith(f"> **{export.UNREVIEWED_LINE}**")
    assert (
        export.ai_json(svc)[1]
        == (svc.run.folder / "composer/investigation-report.json").read_bytes()
    )


def test_decisions_notes_approval_and_audit_are_in_the_report_and_the_package():
    svc = _service("VZ-1c7a5f6b")
    for q in svc.run.questions:
        note = "" if q["question_id"] == "Q_CL_001" else "Receivable rows need a second look."
        decision = "approve" if q["question_id"] == "Q_CL_001" else "further_investigation"
        svc.save_decision(q["question_id"], decision, note, "Analyst A", rv.has_candidates(q))
    target = next(iter(rv.note_targets(svc.run, "Q_CA_001")))
    svc.add_note("Q_CA_001", target, "follow_up", "Check the allowance row.", "Analyst A")
    svc.decide_report("further_investigation", "Analyst A", "Return for receivables.", False)
    md = _md(svc)
    assert "Further Investigation Required** by Analyst A (self-entered)" in md
    assert "Receivable rows need a second look." in md
    assert "Note (Needs follow-up, on " in md and "Check the allowance row." in md
    assert "- Decision: **Approve** by Analyst A" in md
    assert "Report decision: **Returned · further investigation**" in md
    assert "Report note: Return for receivables." in md
    events = svc.audit.events()
    assert f"Audit trail: {len(events)} event(s)" in md
    assert f"hash `{events[-1]['hash'][:16]}" in md
    assert "matches the freeze record" in md
    name, pkg = export.review_package(svc, {"runtime": "382dd147"})
    with zipfile.ZipFile(io.BytesIO(pkg)) as zf:
        packaged = zf.read(next(n for n in zf.namelist() if n.endswith(".md")))
    assert (
        packaged.decode("utf-8").split("# Audit information")[0]
        == md.split("# Audit information")[0]
    )


def test_report_has_no_question_section_for_a_zero_question_run(tmp_path):
    svc = _service("ORCL-1c7a5f6b")
    svc.run.questions = []
    assert "No investigation question was selected by the engine for this run." in _md(svc)
