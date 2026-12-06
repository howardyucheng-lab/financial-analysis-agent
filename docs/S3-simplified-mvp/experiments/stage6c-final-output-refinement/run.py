"""Run only the two isolated final-answer regressions."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

h = Path(__file__).resolve().parent
repo = Path.home() / "Desktop/financial-analysis-agent"
e = repo / "docs/S3-simplified-mvp/experiments"
base = e / "stage6c-final-authorization/raw"
sys.path.insert(0, str(e / "stage6c-e2e-regression"))
import run_regression as runner

cases = ("AAPL-Q_OPM_001", "WMT-Q_OCF_001")
rules = """
Use claims only for affirmative financial statements supported by evidence authorized
for the relevant requirement and within its scope. Cite R2-authorized evidence for
management explanations. Put missing evidence, unresolved findings, and limits on
what can be confirmed in open_questions only, without financial citations. An R1
numeric table does not support a statement about the absence of a management explanation.
Use only comparison_period.target and comparison_period.prior to describe the change.
In a management explanation, explicitly identify the fiscal year to which the causes
apply. Omit all other year-over-year explanations even if the filing passage includes them.
Python separately supplies verified financial metrics. Use claims for authorized management
explanations; if none can be supported, return an empty claims list.
"""

def prepare(name, record, ref):
    old = runner.read(base / (name + ".json"))
    p = old["final_inputs"]
    if not p.get("comparison_period"):
        periods = {tuple(m["period"]) for m in p["financial_context"]
                   if isinstance(m["period"], list) and len(m["period"]) == 2}
        (prior, target), = periods
        assert prior < target
        p["comparison_period"] = {
            "target": {"period_end": target, "fiscal_year": int(target[:4])},
            "prior": {"period_end": prior, "fiscal_year": int(prior[:4])},
        }
    runner.SYSTEM = old["system_prompt"] + rules
    return {**{k: old[k] for k in ("case", "final_model", "selected", "registry", "final_inputs")},
            "system_prompt": runner.SYSTEM}

def main():
    runner.here = h
    runner.prepare = prepare
    runner.load_dotenv(repo / ".env")
    (h / "raw").mkdir(exist_ok=True)
    # Both cases use the same preexisting Final Answer prompt.
    assert len({runner.read(base / (n + ".json"))["system_prompt"] for n in cases}) == 1
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(runner.run, [(n,None,None) for n in cases]))
    out = {}
    for name in cases:
        before = runner.read(base / (name + ".json"))
        after = runner.read(h / "raw" / (name + ".json"))
        assert after["status"] == "completed", after.get("error")
        fin = after["final_answer"]
        assert before["assembled"]["items"] == after["assembled"]["items"]
        assert before["final_answer"]["information_gaps"] == fin["information_gaps"]
        assert after["assembled"]["unresolved_items"] == fin["information_gaps"]
        p = after["final_inputs"]
        assert {k:v for k,v in p.items() if k!="comparison_period"} == before["final_inputs"]
        if name == "AAPL-Q_OPM_001":
            assert not fin["claims"] and fin["information_gaps"]
        else:
            claim, = fin["claims"]
            assert "fiscal 2025 versus fiscal 2024" in claim["claim"]
            assert "2023" not in claim["claim"]
            assert set(claim["evidence_ids"]) == set(p["evidence_authorization"]["R2"]["evidence_ids"])
        r2 = set(p["evidence_authorization"]["R2"]["evidence_ids"])
        claims = fin["claims"]
        assert all(set(c["evidence_ids"]) & r2 for c in claims)
        if name.startswith("AAPL"):
            assert not claims and fin["information_gaps"]
        else:
            assert claims and all("2025" in c["claim"] and "2023" not in c["claim"] for c in claims)
            assert not fin["information_gaps"]
        u = after["final_usage"]
        cached = u["input_token_details"].get("cache_read", 0)
        out[name] = {"period":p["comparison_period"],"before":before["final_answer"],
                     "display":{"verified_financial_metrics":after["assembled"]["items"],
                                "management_explanations":claims,
                                "information_gaps":fin["information_gaps"]},
                     "model_open_questions":fin["open_questions"],"usage":u,"latency_seconds":after["final_seconds"],
                     "estimated_usd":((u["input_tokens"]-cached)*.75+cached*.075+u["output_tokens"]*4.5)/1e6}
    runner.save(h / "comparison.json",out)
    for n,d in out.items():
        print(n, d["display"]["management_explanations"],d["usage"],d["estimated_usd"],d["latency_seconds"])

if __name__=="__main__":
    main()
