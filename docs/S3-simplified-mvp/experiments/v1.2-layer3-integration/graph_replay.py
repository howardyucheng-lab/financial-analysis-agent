"""B4 on the complete workflow: the official graph (question selection to report) with saved SEC and model answers, once with
S3_REPORT_VIEW=classic and once with four.  python graph_replay.py  ->  graph-replay.json
Uses the replay of tests/test_s3_langgraph_equivalence.py, so nothing is downloaded and no model is called."""
import hashlib, json, os, subprocess, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]


def one(job):
    ticker, view, target = job; import pytest, s3_presentation as P, test_s3_langgraph_equivalence as T
    P.subprocess = types.SimpleNamespace(run=subprocess.run, TimeoutExpired=subprocess.TimeoutExpired, CREATE_NO_WINDOW=getattr(subprocess, "CREATE_NO_WINDOW", 0))     # the replay replaces subprocess.run for the engine only
    out = Path(target) / f"{ticker}-{view}"; replay = T.Replay(T.RUNS[ticker], "saved"); replay.output = out
    with pytest.MonkeyPatch.context() as m:
        m.setenv("SEC_USER_AGENT", "offline-replay"); m.setenv(P.SWITCH, view); m.delenv("OPENAI_API_KEY", raising=False)
        for module, name, value in ((T.app, "urlopen", replay.open_url), (T.one_click, "urlopen", replay.open_url), (T.app, "OpenAI", lambda **k: object()), (T.app, "embed", replay.embed), (T.app, "invoke", replay.invoke)): m.setattr(module, name, value)
        def child(command, **kwargs): T.run_s3_graph.main(command[2:]); return types.SimpleNamespace(returncode=0)
        m.setattr(sys, "argv", ["run_s3_one_click.py", ticker, "--output", str(out)]); m.setattr(T.one_click.subprocess, "run", child); T.one_click.main()
    files = {}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        name = p.relative_to(out).as_posix(); data = p.read_bytes()
        if p.suffix == ".json" and name != "composer/presentation.json": data = json.dumps(T.stable(json.loads(data)), sort_keys=True).replace(f"{ticker}-{view}", ticker).encode()     # without run times and the folder name
        files[name] = hashlib.sha256(data).hexdigest()
    four = out / P.FILE; return ticker, view, files, len(replay.calls), json.loads(four.read_bytes())["questions"] if four.is_file() else None


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(4) as ex: res = {(t, v): x for t, v, *x in ex.map(one, [(t, v, tmp) for t in ("SBUX", "PEP") for v in ("classic", "four")])}
    out = {}
    for t in ("SBUX", "PEP"):
        a, b = res[t, "classic"], res[t, "four"]
        out[t] = {"files": len(a[0]), "extra_files_with_the_switch": sorted(set(b[0]) - set(a[0])), "missing_files_with_the_switch": sorted(set(a[0]) - set(b[0])), "files_that_differ": [k for k in a[0] if a[0][k] != b[0].get(k)], "saved_model_answers_used": [a[1], b[1]], "questions_in_the_new_file": len(b[2] or []), "explanations_used_by_the_run": sum(len(q["record"]["recheck"]) for q in b[2] or []), "of_these_accepted_when_checked_again": sum(r[2].startswith("accepted") for q in b[2] or [] for r in q["record"]["recheck"])}
    (HERE / "graph-replay.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1))
