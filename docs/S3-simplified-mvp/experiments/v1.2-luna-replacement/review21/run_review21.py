"""21-question review comparison, option A (FREEZE.json): reuse the PoC's 3 runs for its 8 questions and run the
other 13 questions fresh with both models. The PoC code (run_poc.py) is reused unchanged; only the question list,
ledger, output folder and cap are pointed at this folder.

  python run_review21.py preflight
  python run_review21.py run
"""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "poc"))
import run_poc as P  # noqa: E402  (asserts the PoC freeze, loads the frozen engine)

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
assert sha(HERE / "PLAN.zh-TW.md") == FREEZE["plan_sha256"], "plan changed after freeze"
assert sha(HERE / "additional-labels.json") == FREEZE["additional_labels_sha256"], "labels changed after freeze"
assert sha(HERE.parent / "poc/llm-ledger.json") == FREEZE["poc_ledger_sha256"], "PoC ledger changed"
assert sha(P.ROOT / "scripts/run_s3_mvp.py") == FREEZE["engine_sha256"], "engine changed after freeze"

REUSED = {tuple(x) for x in FREEZE["reused_from_poc"]}
NEW = [tuple(x) for x in FREEZE["questions"] if tuple(x) not in REUSED]
P.LEDGER = HERE / "llm-ledger.json"
P.RUNS = HERE / "runs"
P.CAP = FREEZE["options"]["A_recommended"]["cap_usd"]


def preflight():
    out = []
    for t, q in FREEZE["questions"]:
        saved, rec, _ = P.build(t, q, P.refuse)
        same = rec.get("mini_input") == saved["mini_input"]
        out.append({"question": f"{t}/{q}", "reused_from_poc": (t, q) in REUSED, "mini_input_identical": same})
        print(t, q, "reused" if (t, q) in REUSED else "new", "identical" if same else "DIFFERENT")
    (HERE / "preflight-report.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    if not all(x["mini_input_identical"] for x in out):
        raise SystemExit("preflight failed")
    print(len(NEW), "new questions; preflight passed")


def run():
    P.load_dotenv(P.ROOT / ".env")
    led = P.ledger()
    for rep in (1, 2, 3):
        for arm in ("luna", "mini"):
            for t, q in NEW:
                status = P.call(t, q, arm, rep, led)
                print(f"r{rep} {arm:4s} {t}/{q}: {status}", flush=True)
                if status.startswith("gate"):
                    print("stopped by budget gate; spent", round(P.spent(led), 6))
                    return
                if status.startswith("error") and arm == "luna":
                    print("Luna structured-output failure: regression rule 5; stopping")
                    return
    print("all calls done; spent", round(P.spent(led), 6))


if __name__ == "__main__":
    {"preflight": preflight, "run": run}[sys.argv[1]]()
