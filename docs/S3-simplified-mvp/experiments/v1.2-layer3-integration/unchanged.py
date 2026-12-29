"""Acceptance B4 and B8, and the rollback rehearsal.  python unchanged.py  ->  unchanged.json
B4: the investigation report is the same file as before phase 2 (before.json was recorded at commit 1b0eb37, before any change).
B8: with the switch off, or for an older result without presentation.json, the Markdown report is exactly the one of commit 1b0eb37."""
import hashlib, io, json, os, subprocess, sys, tarfile, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; BASE = "1b0eb37"; sha = lambda b: hashlib.sha256(b).hexdigest(); lf = lambda b: b.replace(b"\r\n", b"\n")
REPORTS = """
import hashlib, json, os, sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, "app"); os.environ["S3_VAR_DIR"] = sys.argv[1]
from s3_ui import report_md, review, run_store, export
fp = {"matches_freeze": True, "computed_runtime": "x" * 64, "frozen_runtime": "x" * 64}; out = {}
for e in run_store.load_catalog(Path(sys.argv[2])):
    run = run_store.load_demo(e["run_id"], Path(sys.argv[2])); svc = review.ReviewService(run, runtime="test")
    text = export.status_block(svc) + report_md.review_edition(svc, fp); note = "The four-category report is not available for this result. The classic view is shown instead."
    out[e["run_id"]] = [hashlib.sha256(text.replace(note + chr(10) * 2, "").encode()).hexdigest(), text.count(note), len(run.questions)]
print(json.dumps(out))
"""


def workflow_step(folder):
    """The report step of the workflow, with the switch on, on a copy of the saved run: report files before and after."""
    import shutil; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]; import s3_presentation as P; from s3_report_composer import write_report
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp); [shutil.copyfile(p, t / p.name) for p in Path(folder).iterdir() if p.is_file() and p.suffix in (".json", ".html") and "prior" not in p.name]
        write_report(t, t / "composer"); names = ("investigation-report.json", "investigation-report.md"); before = [sha((t / "composer" / n).read_bytes()) for n in names]
        os.environ[P.SWITCH] = "classic"; off = P.write_after_report(t); no_file = not (t / P.FILE).exists(); os.environ[P.SWITCH] = "four"; on = P.write_after_report(t); os.environ.pop(P.SWITCH)
        return Path(folder).relative_to(EXP).as_posix(), before == [sha((t / "composer" / n).read_bytes()) for n in names], off is None and no_file, on == "written" and (t / P.FILE).is_file(), sorted(p.name for p in (t / "composer").iterdir())


def main():
    old = json.loads((HERE / "before.json").read_text(encoding="utf-8")); sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]; from s3_report_composer import compose_run
    saved = [k for k, v in old["saved_reports"].items() if sha((EXP / k).read_bytes()) != v]; again = [k for k, v in old["composer_output"].items() if sha((json.dumps(compose_run(EXP / k), ensure_ascii=False, indent=2) + "\n").encode()) != v]
    listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", BASE, "app/demo-data"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    show = lambda n: subprocess.run(["git", "show", f"{BASE}:{n}"], cwd=ROOT, capture_output=True, check=True).stdout; demo = [n for n in listing if lf(show(n)) != lf((ROOT / n).read_bytes())]
    runs = [EXP / k for k in old["composer_output"] if list((EXP / k).glob("*.html"))]; pick = [r for r in runs if r.name in ("live-SBUX", "live-MSFT", "live-NVDA", "live-MDLZ", "live-UNP", "live-ORCL", "live-SHW", "live-VZ") or r.name.startswith("F-forced")]
    with ProcessPoolExecutor(8) as ex: steps = list(ex.map(workflow_step, pick))
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp); (t / "script.py").write_text(REPORTS, encoding="utf-8"); (t / "old").mkdir()
        tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "archive", BASE, "app", "scripts", "src", "pyproject.toml", "docs/S3-simplified-mvp/experiments/v1.2-layer1-integration", "docs/S3-simplified-mvp/experiments/s3-components-refactor"], cwd=ROOT, capture_output=True, check=True).stdout)).extractall(t / "old", filter="data")
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "S3_REPORT_VIEW", "OPENAI_API_KEY")}; py = str(ROOT / ".venv-app/Scripts/python.exe")
        def reports(where, view, data):
            r = subprocess.run([py, "-B", str(t / "script.py"), str(t / f"var-{len(list(t.iterdir()))}"), str(data)], cwd=where, env={**env, **({"S3_REPORT_VIEW": view} if view else {}), "PYTHONUTF8": "1"}, capture_output=True, text=True, encoding="utf-8"); assert r.returncode == 0, r.stderr[-1500:]; return json.loads(r.stdout)
        base = reports(t / "old", None, t / "old/app/demo-data"); no_switch, classic, four = (reports(ROOT, v, ROOT / "app/demo-data") for v in (None, "classic", "four")); without = reports(ROOT, None, t / "old/app/demo-data"); four_without = reports(ROOT, "four", t / "old/app/demo-data")
        new_results = reports(t / "old", None, ROOT / "app/demo-data"); frozen = subprocess.run([py, "-B", "docs/S3-simplified-mvp/experiments/v1.2-layer1-integration/fingerprint.py", "--check"], cwd=t / "old", env=env, capture_output=True, text=True).stdout.strip()
        rolled = subprocess.run([py, "-B", "-c", "import json,sys; sys.path.insert(0,'app'); from s3_ui import run_store; print(sum(1 for e in run_store.load_catalog() if run_store.load_demo(e['run_id'])))"], cwd=t / "old", env=env, capture_output=True, text=True).stdout.strip()
    out = {"B4_saved_reports": len(old["saved_reports"]), "B4_saved_reports_changed": saved, "B4_runs_composed_again": len(old["composer_output"]), "B4_composed_report_differs": again, "B4_demo_files_of_the_previous_commit": len(listing), "B4_demo_files_changed": demo,
           "B4_report_step_with_switch": {"runs": len(steps), "report_files_identical": sum(s[1] for s in steps), "off_writes_nothing": sum(s[2] for s in steps), "on_adds_presentation_json": sum(s[3] for s in steps), "files_in_composer": sorted({tuple(s[4]) for s in steps})},
           "B8_reports": len(base), "B8_no_switch_identical_to_previous_version": no_switch == base, "B8_classic_identical_to_previous_version": classic == base, "B8_older_results_identical_without_switch": without == base, "B8_four_view_differs_from_classic": sum(four[k][0] != base[k][0] and four[k][1] == 0 for k in base), "B8_older_results_with_the_switch_on_show_the_classic_report_plus_a_note": sum(four_without[k][0] == base[k][0] and four_without[k][1] == base[k][2] for k in base),
           "rollback_level_1_switch_back_to_classic_identical": classic == base, "rollback_level_2_previous_runtime": frozen, "rollback_level_2_previous_app_opens_its_demo_results": rolled, "rollback_level_2_previous_app_shows_results_saved_by_the_new_version_unchanged": new_results == base}
    (HERE / "unchanged.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
