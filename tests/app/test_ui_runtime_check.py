"""AC1 and AC2: the engine runtime stays frozen, and the startup check catches any change.

2d77e3b4 is d87ce72d (382dd147 plus the Layer 1 statement fallback) plus the four-category report
(75c5a225) plus the second-review condition (4b4bd462), the year judgement and retrieval F
(32158384), the net margin report (8e00c622), the net margin requirement (af90c736, BC-88) and the
comparison of measure names (BC-60/75/84/90/94) and Luna as the first model (AI-391); these are
off by default. The revenue comparison by amount (03490359, BC-69) and the three corrections for new
companies (cover date, revenue of the income statement, SEC download: BC-66/95/96) have no switch.
"""

import json
import shutil

from s3_ui import runtime_check

FROZEN = "2d77e3b43ea0f27c19081c7c5f724e370e34752c16229721070edc91d8f545d5"


def test_expected_runtime_is_the_frozen_release():
    freeze = json.loads((runtime_check.FREEZE_DIR / "freeze.json").read_bytes())
    assert freeze["status"] == "frozen"
    assert freeze["runtime_tree_sha256"] == runtime_check.EXPECTED_RUNTIME == FROZEN


def test_repository_runtime_matches_freeze():
    result = runtime_check.check()
    assert result.ok, result.reason()
    assert result.actual == FROZEN
    assert result.files == 78


def _copy_runtime(tmp_path):
    manifest = json.loads((runtime_check.FREEZE_DIR / "candidate-fingerprint.json").read_bytes())
    for rel in manifest["runtime_sha256"]:
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(runtime_check.ROOT / rel, target)
    freeze_dir = tmp_path / "freeze"
    freeze_dir.mkdir()
    for name in ("freeze.json", "candidate-fingerprint.json"):
        shutil.copyfile(runtime_check.FREEZE_DIR / name, freeze_dir / name)
    return sorted(manifest["runtime_sha256"]), freeze_dir


def test_copy_with_crlf_line_endings_still_passes(tmp_path):
    files, freeze_dir = _copy_runtime(tmp_path)
    path = tmp_path / next(f for f in files if f.endswith(".py"))
    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert runtime_check.check(tmp_path, freeze_dir).ok


def test_tampered_runtime_file_fails(tmp_path):
    files, freeze_dir = _copy_runtime(tmp_path)
    victim = "scripts/run_s3_one_click.py"
    assert victim in files
    with open(tmp_path / victim, "ab") as handle:
        handle.write(b"\n# tampered\n")
    result = runtime_check.check(tmp_path, freeze_dir)
    assert not result.ok
    assert result.mismatched == [victim]
    assert "changed" in result.reason()


def test_missing_runtime_file_fails(tmp_path):
    files, freeze_dir = _copy_runtime(tmp_path)
    (tmp_path / files[0]).unlink()
    result = runtime_check.check(tmp_path, freeze_dir)
    assert not result.ok and result.missing == [files[0]]


def test_unreadable_freeze_record_fails(tmp_path):
    result = runtime_check.check(tmp_path, tmp_path / "nowhere")
    assert not result.ok and result.error
