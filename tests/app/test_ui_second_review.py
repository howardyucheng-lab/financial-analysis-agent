"""BC-83: a question sent to the second review because only the first review supports it."""

import json
import shutil

from s3_ui import decision_trace as dt
from s3_ui import run_store


def _trace(tmp_path, change):
    folder = tmp_path / "run"
    shutil.copytree(run_store.DEMO_DIR / "SBUX-382dd147", folder)
    path = folder / "Q_OCF_001.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    change(rec)
    path.write_text(json.dumps(rec), encoding="utf-8")
    run = run_store.load_run(folder)
    return {s.key: s for s in dt.build(folder, run.trace, run.question("Q_OCF_001")).stages}


def test_the_reason_for_the_second_review_is_shown(tmp_path):
    def confirmed(rec):
        rec["second_review"] = {"trigger": "first_review_only", "passages": ["p0327"]}
        rec["sol"] = {
            "parsed": {"target_basis": "x", "status": "supported", "claims": [], "reason": "stub"}
        }

    stages = _trace(tmp_path, confirmed)
    assert stages["routing"].result == "Escalated to SOL"
    assert "must be confirmed" in stages["routing"].reason and "p0327" in stages["routing"].reason
    assert ("Second review required", "1 passages") in stages["routing"].details
    assert stages["sol"].execution == "executed"


def test_records_without_the_new_field_read_as_before(tmp_path):
    stages = _trace(tmp_path, lambda rec: None)
    assert stages["routing"].result == "Not escalated"
    assert "No routing condition was raised" in stages["routing"].reason
    assert not any(k == "Second review required" for k, _ in stages["routing"].details)
