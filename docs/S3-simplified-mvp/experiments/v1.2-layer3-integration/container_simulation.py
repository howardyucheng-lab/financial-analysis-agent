"""The phase 1 container check, without Docker, plus the four-category step: copy exactly what .dockerignore allows into an empty folder and run the container check there.
python container_simulation.py   (uses .venv-app; no API key is passed)"""
import fnmatch, json, os, shutil, subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; PY = str(ROOT / ".venv-app/Scripts/python.exe")
rules = [x.strip() for x in (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
allow, deny = [x[1:] for x in rules if x.startswith("!")], [x.replace("**/", "") for x in rules if x.startswith("**/")]
assert rules[0] == "*" and set(rules) == {"*"} | {"!" + x for x in allow} | {"**/" + x for x in deny}
env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "SEC_USER_AGENT", "PYTHONPATH")}
with tempfile.TemporaryDirectory() as tmp:
    image = Path(tmp) / "image"; missing, copied = [], 0
    for entry in allow:
        source = ROOT / entry
        files = [p for p in source.rglob("*") if p.is_file()] if source.is_dir() else [source] if source.is_file() else []
        if not files: missing.append(entry)
        for p in files:
            rel = p.relative_to(ROOT)
            if any(fnmatch.fnmatch(part, d) for part in rel.parts for d in deny): continue
            target = image / rel; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, target); copied += 1
    env["S3_VAR_DIR"] = str(Path(tmp) / "data"); run = lambda *a: subprocess.run([PY, "-B", *a], cwd=image, env=env, capture_output=True, text=True, encoding="utf-8")
    check = run("deploy/container_check.py", "image"); page = HERE.parent / "v1.2-e2e-paired/runs/primary/F-forced-DVN/DVN.html"
    connected = run("-c", "import sys; sys.path[:0] = ['scripts', 'src']; import run_s3_mvp as E; from s3_components import statement_fallback as F; print(E.__file__, F.enabled(), F.locate(sys.argv[1])['statements'])", str(page))
    result = Path(tmp) / "result"; shutil.copytree(page.parent, result, ignore=shutil.ignore_patterns("composer"))      # the report is written again first, as in the workflow
    code = "import sys; sys.path[:0] = ['scripts', 'src']; from pathlib import Path; import s3_presentation as P; from s3_report_composer import write_report; write_report(Path(sys.argv[1]), Path(sys.argv[1], 'composer')); print(P.__file__, P.write_after_report(Path(sys.argv[1])), (Path(sys.argv[1]) / P.FILE).is_file())"
    env["S3_REPORT_VIEW"] = "four"; four = run("-c", code, str(result)); env["S3_REPORT_VIEW"] = "classic"; shutil.rmtree(result / "composer"); classic = run("-c", code, str(result)); state = lambda r: r.stdout.strip().splitlines()[-1].split(".py ")[-1] if r.stdout.strip() else r.stderr[-800:]
    out = {"files_copied": copied, "allow_list_entries_missing": missing, "container_check_exit": check.returncode, "container_check": json.loads(check.stdout.strip().splitlines()[-1]) if check.stdout.strip() else check.stderr[-800:],
           "engine_import_exit": connected.returncode, "inside_the_copy": str(image) in connected.stdout, "four_category_step_with_switch": state(four), "four_category_step_without_switch": state(classic), "switch_and_reader": connected.stdout.strip().split(".py ")[-1] or connected.stderr[-800:]}
if isinstance(out["container_check"], dict): out["container_check"].pop("var_dir", None)      # a local path
(HERE / "container-simulation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1))
