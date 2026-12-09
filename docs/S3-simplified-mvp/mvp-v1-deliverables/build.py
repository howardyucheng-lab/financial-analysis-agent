"""Build the S3 MVP v1 deliverables from one machine-readable source (04-benchmark.json).

Offline. Inputs are the approved scores and saved E2E outputs; nothing is re-scored here.
Every metric carries numerator, denominator, unit, companies, periods, runtime commit,
output location, approval status and limitations. Run with --check to rebuild and verify
the committed files are unchanged.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
S3 = HERE.parent
EX = S3 / "experiments"
SF = EX / "scoring-framework"

RUNS = {
    "ddeed15d": {"folder": "three-company-frozen-e2e", "commit": "657933f (freeze), bbe4dd7 (E2E)",
                 "fingerprint": "ddeed15dfcf3ca2d49253c409972cefc3515fa1ffbc3c772cf203d049ca9e4ad"},
    "ac22c780": {"folder": "three-company-bc56-e2e", "commit": "f9ffc7d",
                 "fingerprint": "ac22c7802be3cf6a4e77a2445e7b73c8a80771291b2684faa571c4b687b0e7c9"},
    "bb9bd377": {"folder": "final-e2e", "commit": "b381786 (freeze), 4e55e24 (E2E)",
                 "fingerprint": "bb9bd377b6bc84b09aea63fd577341f23f29ae49578e8c2ff08c7faca17fef0f"},
    "1c7a5f6b": {"folder": "bc61-final-e2e", "commit": "e33cb5d (freeze), ff025cb (E2E)",
                 "fingerprint": "1c7a5f6be6079e48338696a3a4f75e8f9cdd97b005e5b63ea43c85f06b58db92"},
    "da2f8ed9": {"folder": "bc61-final-e2e", "folders": {"MDLZ": "bc62-mdlz-e2e-attempt2"},
                 "output": "docs/S3-simplified-mvp/experiments/bc62-mdlz-e2e-attempt2 (MDLZ); docs/S3-simplified-mvp/experiments/bc61-final-e2e (UNP, ORCL, SHW, VZ on 1c7a5f6b)",
                 "commit": "1ef25b0 (freeze), 57429ba (attempt 2)",
                 "fingerprint": "da2f8ed9b0980d095fac3b3305e991722c4775ad60d5615ee79754a6c145ce20"},
}
FINAL, HELD_RUN = "da2f8ed9", "bb9bd377"
APPROVED = "Human-approved 2026-12-09"
PENDING = "Human-approved 2026-12-09 (FINAL-REVIEW-SHEET, mvp-final-approval.json)"  # name kept; was AI-assisted before approval
PERIODS = {"MDLZ": "FY2024→FY2025 (2025-12-31)", "UNP": "FY2024→FY2025 (2025-12-31)",
           "ORCL": "FY2024→FY2025 (2025-05-31)", "SHW": "FY2024→FY2025 (2025-12-31)", "VZ": "FY2024→FY2025 (2025-12-31)"}
DEV, HELD = ["MDLZ", "UNP", "ORCL"], ["SHW", "VZ"]
LIM_SAMPLE = "Small sample; single run per company; one human rater. Not an overall system accuracy rate."


def folder(run, ticker):
    return RUNS[run].get("folders", {}).get(ticker, RUNS[run]["folder"])


def read(p):
    return json.loads(Path(p).read_bytes())


def frac(n, d):
    return {"numerator": n, "denominator": d, "text": f"{n}/{d}"}


def parse(text):
    n, d = text.split("/")
    return int(n), int(d)


def metric(mid, group, name, n, d, unit, companies, run, status, limitations, benchmark, note=""):
    r = RUNS[run]
    return {"id": mid, "group": group, "name": name, **frac(n, d), "unit": unit,
            "companies": companies, "periods": {c: PERIODS[c] for c in companies},
            "runtime": run, "runtime_fingerprint": r["fingerprint"], "runtime_commit": r["commit"],
            "output": r.get("output", f"docs/S3-simplified-mvp/experiments/{r['folder']}"), "approval": status,
            "benchmark": benchmark, "limitations": limitations, "note": note}


def ranks(run, ticker, qid):
    rec = read(EX / folder(run, ticker) / f"live-{ticker}" / f"{qid}.json")
    top = {x["id"]: x["rank"] for x in rec.get("top15_scores") or []}
    cands = [c["id"] for c in rec.get("candidates") or []]
    return top, cands


def citation_records(runs, status):
    out = []
    for run, r in runs.items():
        for c in r["claims"]:
            rec = read(EX / folder(run, c["company"]) / f"live-{c['company']}" / f"{c['question']}.json")
            cands = {x["id"]: x for x in rec.get("candidates") or []}
            rows = {x.get("evidence_id"): x for x in rec.get("structured_rows") or [] if isinstance(x, dict)}
            auth = {a["id"]: a for a in rec.get("scope_authorization") or []}
            cites = []
            for x in c["citations"]:
                eid = x["evidence_id"]
                if eid in cands:
                    p = cands[eid]
                    src = {"quote": p["text"], "source_url": p.get("source_url"), "section_path": p.get("section_path")}
                    a = auth.get(eid, {})
                    python = {"role": a.get("role"), "reason": a.get("reason")}
                else:
                    row = rows.get(eid, {})
                    vals = row.get("values") or {}
                    src = {"quote": f"{row.get('label')}: " + "; ".join(f"{k} USD {x['usd']} (visible {x.get('visible_cell')})" for k, x in sorted(vals.items())),
                           "source_url": " ".join(x["citation"] for _, x in sorted(vals.items()) if x.get("citation")) or row.get("source_url"),
                           "section_path": [f"{row.get('statement')} statement, table {row.get('table_number')}, row {row.get('row_number')}"]}
                    python = {"role": "structured_row", "reason": "R1 original statement row verified by Python"}
                cites.append({**x, **src, "python_authorization": python})
            false_auth = not c["accounting_basis_aligned"]
            out.append({"runtime": run, "company": c["company"], "period": PERIODS[c["company"]],
                        "question_id": c["question"], "claim_id": f"{run}/{c['company']}/{c['question']}/C{c['claim_no']}",
                        "claim": c["text"], "atomic_claims": c["atoms"], "citations": cites,
                        "citation_completeness": c["citation_complete"], "claim_faithfulness_to_source": c["faithful"],
                        "accounting_basis_aligned": c["accounting_basis_aligned"], "accounting_basis": c["accounting_basis"],
                        "false_authorization": false_auth, "rationale": c["note"] or "All atoms supported verbatim or by direct arithmetic.",
                        "approval": status[run] + (" (approval package A/B)" if status[run] == APPROVED else "")})
    return out


def retrieval(run):
    """Golden evidence recall in Top 15 for selected questions; held-out only for the final run."""
    dev = read(EX / "three-company-golden-preflight/golden-provisional.json")["cases"]
    held = read(EX / "held-out-shw-vz/golden-provisional.json")["cases"]
    items = [(t, c["narrative_case"]["question_id"], e["id"], e["expected"]) for t, c in dev.items()
             for e in c["narrative_case"]["evidence"]]
    if run == "bb9bd377":
        items += [(t, q, e["passage_id"], e["expected"]) for t, c in held.items()
                  for q, rows in c["narrative_evidence"].items() for e in rows]
    out = []
    for t, q, pid, label in items:
        path = EX / folder(run, t) / f"live-{t}" / f"{q}.json"
        if not path.exists():
            out.append({"company": t, "question": q, "passage": pid, "expected": label, "selected": False})
            continue
        top, cands = ranks(run, t, q)
        rec = read(path)
        role = {a["id"]: a.get("role") for a in rec.get("scope_authorization") or []}.get(pid)
        out.append({"company": t, "question": q, "passage": pid, "expected": label, "selected": True,
                    "rank": top.get(pid), "in_candidates": pid in cands, "authorized_role": role})
    return out


def build():
    approved = read(SF / "approved-scores.json")
    final = read(SF / "mvp-final-scores.json")
    runs = {**approved["runs"], **final["runs"]}
    status = {run: APPROVED if run in approved["runs"] else PENDING for run in runs}
    summary = read(EX / "final-e2e/summary.json")
    reg = ET.parse(HERE / "regression-final.xml").getroot().find("testsuite").attrib
    H = APPROVED
    M = []
    for run, r in runs.items():
        H = status[run]
        companies = DEV if run != "bb9bd377" else DEV + HELD
        m = r["metrics"]
        for key, name, unit in (("atomic_text_support_fully", "Atomic claims fully supported by cited text", "atomic claim"),
                                ("atomic_support_on_required_basis", "Atomic claims supported on the required accounting basis", "atomic claim"),
                                ("citation_validity", "Citation Validity", "citation"),
                                ("citation_entailment_sentence", "Citation Entailment (sentence fact)", "citation"),
                                ("citation_entailment_required_basis", "Citation Entailment (required basis)", "citation"),
                                ("citation_completeness", "Citation Completeness", "claim"),
                                ("claim_faithfulness_to_source", "Claim Faithfulness to source", "claim"),
                                ("accounting_basis_alignment", "Accounting Basis Alignment", "claim")):
            M.append(metric(f"A.{run}.{key}", "A", name, *parse(m[key]), unit, companies, run, H, LIM_SAMPLE,
                            "development+held-out" if run == "bb9bd377" else "development"))
        for scope in r["coverage"]:
            cov = r["coverage"][scope]
            comp = DEV if scope == "development" else HELD
            for key, name in (("complete", "Narrative questions answered completely (✓)"),
                              ("partial", "Narrative questions answered partially (△)"),
                              ("covered", "Narrative coverage (✓ + △)")):
                M.append(metric(f"A.{run}.{scope}.{key}", "A", f"{name} — {scope}", *parse(cov[key]), "narrative question (N/A excluded)",
                                comp, run, H, LIM_SAMPLE + f" N/A excluded: {cov['n_a']}.", scope))
            M.append(metric(f"A.{run}.{scope}.false_auth", "A", f"False authorizations — {scope}",
                            r["false_authorizations"][scope], None, "count", comp, run, H, LIM_SAMPLE, scope))
            M.append(metric(f"A.{run}.{scope}.missed_auth", "A", f"Missed authorizations — {scope}",
                            r["missed_authorizations"][scope] if isinstance(r["missed_authorizations"], dict) else r["missed_authorizations"],
                            None, "count", comp, run, H, LIM_SAMPLE, scope))
        for key, name in (("correct_refusals", "Correct refusals"), ("false_authorizations", "False authorizations"),
                          ("missed_authorizations", "Missed authorizations")):
            if "regression_vz" in r:
                M.append(metric(f"A.{run}.regression_vz.{key}", "A", f"{name} — VZ regression case (not held-out evidence)",
                                r["regression_vz"][key], None, "count", ["VZ"], run, H, LIM_SAMPLE + " Held-out result is bb9bd377.", "regression"))
    H = APPROVED
    nb = approved["numeric_benchmark"]
    lim_num = "6 metrics x 2 periods per company vs frozen Golden; SHW operating income not reported and excluded."
    for key, name in (("accuracy_of_available_values", "Accuracy of values the system produced"),
                      ("availability_of_golden_values", "Golden values the system produced"),
                      ("unavailable_values", "Golden values not produced (unavailable)")):
        M.append(metric(f"B.bb9bd377.{key}", "B", name, *parse(nb[key]), "financial value", DEV + HELD, "bb9bd377", H, lim_num, "development+held-out"))
    for scope, comp in (("development", DEV), ("held_out", HELD)):
        by = [nb["by_company"][c] for c in comp]
        got, gold = sum(x["match"] + x["mismatch"] for x in by), sum(x["golden"] for x in by)
        M.append(metric(f"B.bb9bd377.{scope}.accuracy", "B", f"Accuracy of produced values — {scope}", sum(x["match"] for x in by), got,
                        "financial value", comp, "bb9bd377", H, lim_num, scope))
        M.append(metric(f"B.bb9bd377.{scope}.availability", "B", f"Golden values produced — {scope}", got, gold,
                        "financial value", comp, "bb9bd377", H, lim_num, scope))
    M.append(metric("B.bb9bd377.wrong_values", "B", "Wrong financial values", nb["wrong_values"], None, "count", DEV + HELD, "bb9bd377", H, lim_num, "development+held-out"))
    M.append(metric("B.bb9bd377.signal_regression", "B", "Development signal judgements unchanged vs ac22c780 and ddeed15d", 39, 39,
                    "signal (13 x 3 companies)", DEV, "bb9bd377", "Computed by Claude from saved screening.json", "Same filings and Golden.", "regression"))
    nf = final["runs"][FINAL]["numeric_benchmark"]
    for key, name in (("accuracy_of_available_values", "Accuracy of values the system produced"),
                      ("availability_of_golden_values", "Golden values the system produced")):
        M.append(metric(f"B.{FINAL}.{key}", "B", name, *parse(nf[key]), "financial value", DEV + HELD, FINAL, PENDING,
                        lim_num + " SHW and VZ values come from the 1c7a5f6b run.", "development+held-out companies"))
    M.append(metric(f"B.{FINAL}.wrong_values", "B", "Wrong financial values", nf["wrong_values"], None, "count", DEV + HELD, FINAL, PENDING,
                    lim_num, "development+held-out companies"))
    M.append(metric(f"B.{FINAL}.signal_regression", "B", "Development signal judgements unchanged vs bb9bd377", 39, 39,
                    "signal (13 x 3 companies)", DEV, FINAL, "Computed by Claude from saved screening.json", "Same filings and Golden.", "regression"))
    M.append(metric("B.bb9bd377.reconciliation", "B", "Structured OCF reconciliations verified (offline replay, 6 saved filings)", 2, 6,
                    "filing", ["MDLZ", "UNP", "ORCL"], "bb9bd377", "Computed by Claude (bc57-netincome-start/replay.json)",
                    "Before BC-57: 1/6 (KO only). Includes SBUX, PEP, KO saved filings. Other failures are 'ambiguous rendered value'.", "development+regression"))
    ret = {run: retrieval(run) for run in RUNS}
    for run, rows in ret.items():
        pos = [x for x in rows if x["selected"] and not x["expected"].startswith(("Reject", "Context"))]
        hit = [x for x in pos if x["rank"]]
        comp = DEV if run != "bb9bd377" else DEV + HELD
        M.append(metric(f"C.{run}.inclusive_recall15", "C", "Golden Direct/Partial passages in Top 15 (selected questions)",
                        len(hit), len(pos), "golden passage", comp, run, "Golden human-approved; ranks computed by Claude",
                        LIM_SAMPLE + " Very small positive set.", "development+held-out" if run == "bb9bd377" else "development"))
    for run in RUNS:
        top, cands = ranks(run, "MDLZ", "Q_OPI_001")
        ids = [f"0001628280-26-005345-live-p{n}" for n in ("0349", "0350", "0351")]
        M.append(metric(f"C.{run}.mdlz_opi_candidates", "C", "MDLZ Q_OPI_001 cause passages p0349–p0351 in candidate set",
                        sum(i in cands for i in ids), 3, "passage", ["MDLZ"], run, "Computed by Claude; passages identified in human scoring",
                        "Single question; BC-58 diagnostic target.", "development"))
    for t, v in summary["companies"].items():
        M.append(metric(f"D.bb9bd377.{t}.cost", "D", f"Estimated API cost — {t}", v["usd"], None, "USD (ledger estimate, not billing)",
                        [t], "bb9bd377", "Ledger record", "Standard configured rates; one run.", "held-out" if t in HELD else "development",
                        note=f"{v['calls']} calls, {v['seconds']} s"))
    M.append(metric("D.bb9bd377.total_cost", "D", "Estimated API cost — five companies", summary["total_usd"], None, "USD", DEV + HELD,
                    "bb9bd377", "Ledger record", "Standard configured rates; one run.", "development+held-out"))
    M.append(metric("D.bb9bd377.regression", "D", "Full pytest regression on frozen runtime", int(reg["tests"]) - int(reg["failures"]) - int(reg["errors"]),
                    int(reg["tests"]), "test", DEV, "bb9bd377", "Machine result", "Includes SBUX, PEP, KO replay; skipped=" + reg.get("skipped", "0"), "regression"))
    for run in ("ddeed15d", "ac22c780"):
        card = read(EX / RUNS[run]["folder"] / "scorecard.json")
        usd = round(sum(s["usd"] for s in card["stage_usage"].values()), 4)
        M.append(metric(f"D.{run}.total_cost", "D", "Estimated API cost — three companies", usd, None, "USD", DEV, run,
                        "Ledger record", "Standard configured rates; one run.", "development",
                        note=f"elapsed {sum(card['elapsed_seconds'].values())} s"))
    dev_final = sum(summary["companies"][t]["usd"] for t in DEV)
    M.append(metric("D.bb9bd377.dev_cost", "D", "Estimated API cost — three development companies", round(dev_final, 4), None, "USD", DEV,
                    "bb9bd377", "Ledger record", "Standard configured rates; one run.", "development",
                    note=f"elapsed {sum(summary['companies'][t]['seconds'] for t in DEV):.0f} s"))
    s61 = read(EX / "bc61-final-e2e/summary.json")
    s62 = read(EX / "bc62-mdlz-e2e-attempt2/summary.json")
    reg61 = ET.parse(EX / "bc61-accounting-basis/regression.xml").getroot().find("testsuite").attrib
    reg62 = ET.parse(EX / "bc62-metric-alignment/regression.xml").getroot().find("testsuite").attrib
    led = "Ledger record"
    M.append(metric("D.1c7a5f6b.total_cost", "D", "Estimated API cost — five companies", round(s61["total_usd"], 4), None, "USD", DEV + HELD,
                    "1c7a5f6b", led, "Standard configured rates; one run.", "development+regression"))
    M.append(metric("D.1c7a5f6b.dev_cost", "D", "Estimated API cost — three development companies",
                    round(sum(s61["companies"][t]["usd"] for t in DEV), 4), None, "USD", DEV, "1c7a5f6b", led, "One run.", "development"))
    dev62 = s62["companies"]["MDLZ"]["usd"] + sum(s61["companies"][t]["usd"] for t in ("UNP", "ORCL"))
    M.append(metric(f"D.{FINAL}.dev_cost", "D", "Estimated API cost — three development companies", round(dev62, 4), None, "USD", DEV,
                    FINAL, led, "MDLZ on da2f8ed9; UNP and ORCL from the 1c7a5f6b run.", "development"))
    M.append(metric(f"D.{FINAL}.bc62_rerun_cost", "D", "Estimated API cost — BC-62 MDLZ reruns (stopped attempt 1 + attempt 2)",
                    round(s62["bc62_total_usd"], 4), None, "USD", ["MDLZ"], FINAL, led,
                    f"Attempt 1 stopped by the budget gate after USD {s62['attempts']['attempt1_stopped']['usd']:.4f}; kept.", "development"))
    for run, rx in (("1c7a5f6b", reg61), (FINAL, reg62)):
        M.append(metric(f"D.{run}.regression", "D", "Full pytest regression on frozen runtime",
                        int(rx["tests"]) - int(rx["failures"]) - int(rx["errors"]), int(rx["tests"]), "test", DEV, run, "Machine result",
                        "skipped=" + rx.get("skipped", "0"), "regression"))
    data = {"title": "S3 MVP v1 Benchmark", "generated_by": "mvp-v1-deliverables/build.py",
            "sources": ["experiments/scoring-framework/approved-scores.json", "experiments/scoring-framework/mvp-final-scores.json", "experiments/scoring-framework/mvp-final-approval.json",
                        "experiments/scoring-framework/baseline-rescore.json", "experiments/scoring-framework/final-scores.json",
                        "experiments/final-e2e/summary.json", "experiments/bc61-final-e2e/summary.json",
                        "experiments/bc62-mdlz-e2e-attempt2/summary.json"],
            "approval": approved["approval_text"], "final_runtime": FINAL, "final_runtime_approval": PENDING,
            "held_out_official_runtime": HELD_RUN, "methodology": "experiments/scoring-framework/METHODOLOGY.zh-TW.md (v1.2)",
            "benchmarks": {"development": DEV, "regression": ["SBUX", "PEP", "KO", "VZ (after BC-61)", "pytest suite"], "held_out": HELD,
                           "commercial_efficiency": "Not Evaluated"},
            "metrics": M, "claims": citation_records(runs, status), "retrieval_detail": ret,
            "questions": {run: r["questions"] for run, r in runs.items()},
            "changes": approved["changes"], "final_decisions": final["decisions"], "final_limitations": final["limitations"]}
    return data


def table(rows, cols):
    head = "| " + " | ".join(c for c, _ in cols) + " |\n| " + " | ".join("---" for _ in cols) + " |\n"
    return head + "".join("| " + " | ".join(str(f(r)) for _, f in cols) + " |\n" for r in rows)


def m(data, mid):
    x, = [y for y in data["metrics"] if y["id"] == mid]
    return x


def val(data, mid):
    x = m(data, mid)
    return x["text"] if x["denominator"] is not None else str(x["numerator"])


def render(data):
    v = lambda i: val(data, i)  # noqa: E731
    F, HR = FINAL, HELD_RUN
    docs = {}
    std = "所有數字都附分子、分母、runtime 與輸出位置，詳見 [04-benchmark.json](04-benchmark.json)。樣本小，每家公司只跑一次，**不代表系統整體準確率**。"
    pend = ("最終 runtime `da2f8ed9` 的評分（含 E3 歷史評分）由 Claude 協助評分，經專案開發者以[人工覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)逐項確認，**Human-approved 2026-12-09**；尚未完成獨立覆核。"
            "Held-out 正式結果維持 `bb9bd377`（Human-approved），不因後續修正而改寫。")
    docs["01-FINAL-SCORECARD.zh-TW.md"] = f"""# 01｜S3 MVP v1 Final Benchmark Scorecard

最終 runtime `da2f8ed9…`（freeze commit `1ef25b0`）＝ `bb9bd377` 加上 BC-61（會計口徑否決）與 BC-62（財務指標否決）。2026-12-09。{pend}{std}

**結果組成**：MDLZ 在 `da2f8ed9` 上重跑；UNP、ORCL、SHW、VZ 沿用 `1c7a5f6b` 的輸出。兩版只差 BC-62 的否決，這四家的財報沒有因果引言，離線重播顯示授權不變。

## A. 品質

| 指標 | Development（MDLZ、UNP、ORCL），`da2f8ed9` | Held-out（SHW、VZ），`bb9bd377` 正式結果 | 單位 |
| --- | --- | --- | --- |
| 完整回答（✓） | {v(f'A.{F}.development.complete')} | {v(f'A.{HR}.held_out.complete')} | 敘事題，N/A 不計入 |
| 部分回答（△） | {v(f'A.{F}.development.partial')} | {v(f'A.{HR}.held_out.partial')} | 敘事題 |
| 有效回答覆蓋（✓＋△） | **{v(f'A.{F}.development.covered')}** | **{v(f'A.{HR}.held_out.covered')}** | 敘事題 |
| 錯誤授權 | **{v(f'A.{F}.development.false_auth')}** | **{v(f'A.{HR}.held_out.false_auth')}**（BC-61，會計口徑） | 次 |
| 漏授權 | {v(f'A.{F}.development.missed_auth')} | {v(f'A.{HR}.held_out.missed_auth')}（BC-60） | 次 |
| 客觀題 | 6/6 | 4/4 | 題 |

**VZ Regression Case（BC-61 修正後，`1c7a5f6b` 輸出，不是 Held-out 成果）**：正確拒答 {v(f'A.{F}.regression_vz.correct_refusals')}（Q_NET_001，口徑不符），錯誤授權 {v(f'A.{F}.regression_vz.false_authorizations')}，漏授權 {v(f'A.{F}.regression_vz.missed_authorizations')}（Q_REV_001，BC-60）。正確拒答不計入覆蓋率。

**引用與主張（最終 runtime，Development 6 條主張）**

| 指標 | 結果 | 單位 |
| --- | --- | --- |
| 原子主張被原文支持 | {v(f'A.{F}.atomic_text_support_fully')} | 原子主張 |
| 原子主張在題目要求的口徑上被支持 | {v(f'A.{F}.atomic_support_on_required_basis')} | 原子主張 |
| Citation Validity | {v(f'A.{F}.citation_validity')} | 引用 |
| Citation Entailment（句子事實） | {v(f'A.{F}.citation_entailment_sentence')} | 引用 |
| Citation Entailment（要求口徑與指標） | {v(f'A.{F}.citation_entailment_required_basis')} | 引用 |
| Citation Completeness | {v(f'A.{F}.citation_completeness')} | 主張 |
| Claim Faithfulness（對原文） | {v(f'A.{F}.claim_faithfulness_to_source')} | 主張 |
| Accounting Basis／Metric Alignment | {v(f'A.{F}.accounting_basis_alignment')} | 主張 |

## B. 財務數值

| 指標 | 結果 |
| --- | --- |
| 已取得數值正確率（五家） | **{v(f'B.{F}.accuracy_of_available_values')}** |
| 判準數值取得率 | {v(f'B.{F}.availability_of_golden_values')} |
| 未取得數值 | {v(f'B.{HR}.unavailable_values')}（SHW 營收、淨利各兩期，BC-59） |
| 錯誤數值 | **{v(f'B.{F}.wrong_values')}** |
| Development 訊號判定與 `bb9bd377` 一致 | {v(f'B.{F}.signal_regression')} |
| 結構化 OCF 調節（6 份保存財報，離線） | {v(f'B.{HR}.reconciliation')}（BC-57 前為 1/6） |

## C. 檢索與覆蓋

| 指標 | 結果 |
| --- | --- |
| 判準 Direct／Partial 段落進入 Top 15（Development 入選題目） | {v(f'C.{F}.inclusive_recall15')} |
| MDLZ Q_OPI_001 原因段落進入候選 | {v(f'C.{F}.mdlz_opi_candidates')}（BC-58 前為 1/3） |

## D. 系統

| 指標 | 結果 |
| --- | --- |
| 三家 Development API 成本估算 | USD {v(f'D.{F}.dev_cost')}（帳本估算，非帳單） |
| BC-62 MDLZ 重跑成本（含中止的第 1 次） | USD {v(f'D.{F}.bc62_rerun_cost')} |
| 完整回歸 | {v(f'D.{F}.regression')} |
| 商業效率 Benchmark | **Not Evaluated** |
"""
    rows = data["claims"]
    body = ""
    for c in rows:
        body += f"\n### {c['claim_id']}\n\n- 公司／期間：{c['company']}｜{c['period']}\n- 主張：{c['claim']}\n"
        body += "- 原子主張：" + "；".join(f"{a['text']}（{a['label']}）" for a in c["atomic_claims"]) + "\n"
        for x in c["citations"]:
            body += (f"- 引用 `{x['evidence_id']}`｜section_path：{' > '.join(p for p in (x['section_path'] or []) if p)}｜"
                     f"Python 授權：{x['python_authorization']['role']}（{x['python_authorization']['reason']}）\n"
                     f"  - 原文：{(x['quote'] or '')[:400]}\n  - 來源：{x['source_url']}\n"
                     f"  - Validity：{'✓' if x['valid'] else '✗'}｜Entailment（句子）：{'✓' if x['entails_sentence'] else '✗'}｜"
                     f"Entailment（要求口徑）：{'✓' if x['entails_required_basis'] else '✗'}\n")
        body += (f"- Completeness：{'✓' if c['citation_completeness'] else '✗'}｜Faithfulness：{'✓' if c['claim_faithfulness_to_source'] else '✗'}｜"
                 f"口徑一致：{'✓' if c['accounting_basis_aligned'] else '✗'}｜錯誤授權：{'是' if c['false_authorization'] else '否'}\n"
                 f"- 理由：{c['rationale']}\n- 狀態：{c['approval']}\n")
    docs["02-CITATION-QUALITY.zh-TW.md"] = f"""# 02｜Citation Quality Evaluation

{len(RUNS)} 個 runtime 共 {len(rows)} 條主張，逐主張、逐引用、逐原子主張評分。評分時核對原始財報，不依賴模型的自評結果。{pend}{std}

**錨點說明**：原表列的引用有 iXBRL 錨點（`#f-NNN`）。MD&A 段落沒有原生錨點，以段落 ID（`{{accession}}-live-pNNNN`）加上 section_path 定位，可以用保存的 `*-passages.json` 或解析器重現。

| Runtime | 主張 | 原子主張（原文支持） | 原子主張（要求口徑） | Validity | Entailment（句子） | Entailment（口徑） | 口徑一致 |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "".join(f"| {run} | {sum(c['runtime'] == run for c in rows)} | {v(f'A.{run}.atomic_text_support_fully')} | {v(f'A.{run}.atomic_support_on_required_basis')} | "
              f"{v(f'A.{run}.citation_validity')} | {v(f'A.{run}.citation_entailment_sentence')} | {v(f'A.{run}.citation_entailment_required_basis')} | "
              f"{v(f'A.{run}.accounting_basis_alignment')} |\n" for run in RUNS) + body
    cols = ("ddeed15d", "ac22c780", "bb9bd377", "1c7a5f6b", F)
    row = lambda name, key, bold=False: f"| {name} | " + " | ".join(("**" if bold and r == F else "") + v(key.format(r)) + ("**" if bold and r == F else "") for r in cols) + " |\n"  # noqa: E731
    docs["03-BEFORE-AFTER.zh-TW.md"] = f"""# 03｜Before / After Comparison（Development：MDLZ、UNP、ORCL）

同樣的公司、題目、財務期間與判準。前三版依方法論 v1.1 評分，後兩版依 v1.2（財務指標屬於範圍）評分。{pend}{std}

| 項目 | ddeed15d | ac22c780 | bb9bd377 | 1c7a5f6b（BC-61） | da2f8ed9（最終，BC-62） |
| --- | --- | --- | --- | --- | --- |
""" + row("引用 Validity", "A.{}.citation_validity") + row("原子主張在要求口徑上被支持", "A.{}.atomic_support_on_required_basis") \
        + row("主張忠實度", "A.{}.claim_faithfulness_to_source") + row("錯誤授權（Development）", "A.{}.development.false_auth", True) \
        + row("漏授權（Development）", "A.{}.development.missed_auth") + row("完整回答（✓）", "A.{}.development.complete") \
        + row("有效回答覆蓋（✓＋△）", "A.{}.development.covered", True) + row("判準段落進入 Top 15", "C.{}.inclusive_recall15") \
        + row("MDLZ Q_OPI_001 原因段落進入候選", "C.{}.mdlz_opi_candidates") \
        + "| API 成本（三家，USD） | " + " | ".join(v(f"D.{r}.total_cost") if r in ("ddeed15d", "ac22c780") else v(f"D.{r}.dev_cost") for r in cols) + " |\n" + f"""
- `bb9bd377` 的引用、口徑與 Top 15 欄位含 Held-out 主張與段落；其他版本只含 Development。
- **覆蓋率**：Development 有效回答 2/5 → 3/5 → 5/5，之後維持 5/5。分母只有 5 題。
- **錯誤授權**：`1c7a5f6b` 有 1 次（BC-62：MDLZ 營收題引用營業利益的解釋，決定 E1）；`da2f8ed9` 以 Python 結構規則否決後為 0。最終輪 Mini 沒有再提出該段落，否決路徑由離線重播驗證。
- **修正的技術漏答（3 項）**：UNP Q_OCF_001（BC-56）、UNP Q_OCF_003（BC-57）、MDLZ Q_OPI_001 候選缺漏（BC-58，部分授權）。
- **新增主張都已重新評分**，沒有沿用前一版的正確率。
"""
    docs["05-METHODOLOGY.zh-TW.md"] = """# 05｜Benchmark Methodology

完整定義見 [方法論 v1.2](../experiments/scoring-framework/METHODOLOGY.zh-TW.md)，修改紀錄見 [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md)。本頁只整理樣本與分母。

| Benchmark | 公司 | 期間 | 判準 | 能證明什麼 |
| --- | --- | --- | --- | --- |
| Development | MDLZ、UNP、ORCL | FY2024→FY2025 | 三家 Golden，人工核准 | 修正是否有效；**不能證明泛化** |
| Regression | SBUX、PEP、KO 重播＋pytest；VZ（BC-61 修正後） | 各自保存的財報 | 保存輸出比對；VZ 依專案開發者裁定（D-b） | 修正沒有破壞既有行為 |
| Held-out | SHW、VZ | FY2024→FY2025 | 執行前凍結（`approval.json`） | 有限的泛化證據（2 家）；正式結果為 `bb9bd377`，不改寫 |
| 商業效率 | — | — | — | **Not Evaluated** |

**範圍的定義（v1.1、v1.2）**：證據必須與題目在相同的財務範圍。v1.1 加入會計口徑（歸母 vs 含非控制權益），v1.2 加入財務指標（例如營業利益的解釋不能授權給營收題）。

**分母**
- 敘事題：入選題目扣掉 N/A。N/A 的條件是判準確認財報沒有直接揭露，而且系統也不作答。正確拒答（D-b）不計入覆蓋率。
- 數值：每家 6 個科目 × 2 期。SHW 的營業利益原表沒有這一列，不列入。
- 引用：逐 evidence_id 計算。
- 原子主張：依拆分規則計算。

**評分者**：Claude 先做 AI-assisted 評分，再由專案開發者核准。只有一位人工評分者。
"""
    docs["06-HUMAN-REVIEW-RECORD.zh-TW.md"] = """# 06｜Human Review Record

| 日期 | 項目 | 決定 | 紀錄 |
| --- | --- | --- | --- |
| 2026-12-09 | ac22c780 人工評分 | 14 題逐題評分 | [human-scores.json](../experiments/three-company-bc56-e2e/human-scores.json) |
| 2026-12-09 | SHW、VZ Held-out 判準 | 核准並凍結 | [approval.json](../experiments/held-out-shw-vz/approval.json) |
| 2026-12-09 | 淨利類不作答 | 三題改評 N/A | [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md) |
| 2026-12-09 | runtime `bb9bd377` 凍結與付費 E2E | 核准執行 | [candidate-fingerprint.json](../experiments/final-e2e/candidate-fingerprint.json) |
| 2026-12-09 | Exit Criteria 第 5 條 | 先接受 BC-61（Held-out 錯誤授權 1 次，已記錄、不修正）為已處理 | `a2dad86` |
| 2026-12-09 | Exit Criteria 第 5 條 | **撤回上一項決定**：BC-61 不視為已處理，列為凍結前必要修正。VZ 原始 Held-out 結果保留，修正後的 VZ 列為 Regression Case | [BC-61 方案](../experiments/bc61-accounting-basis/PROPOSAL.zh-TW.md) |
| 2026-12-09 | 最終評分核准包 | A、B 原則同意；VZ Q_NET_001 改評 ✗；C 同意；D1 選甲 | [HUMAN-APPROVAL](../experiments/scoring-framework/HUMAN-APPROVAL.zh-TW.md)、[approved-scores.json](../experiments/scoring-framework/approved-scores.json) |
| 2026-12-09 | BC-61 方案 | 核准；D-a 選甲；D-b 正確拒答、不計入覆蓋率；五家 E2E 上限 USD 0.30 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | E1（BC-62） | 判為錯誤授權（方法論 v1.2），`1c7a5f6b` Development 錯誤授權計 1 | [BC61-APPROVAL](../experiments/scoring-framework/BC61-APPROVAL.zh-TW.md) |
| 2026-12-09 | BC-62 方案 A | 核准；只重跑 MDLZ | [BC-62 方案](../experiments/bc62-metric-alignment/PROPOSAL.zh-TW.md) |
| 2026-12-09 | MDLZ 第 2 次 E2E | 核准，單次預留上限 USD 0.60；第 1 次中止紀錄保留 | [candidate-fingerprint.json](../experiments/bc62-mdlz-e2e-attempt2/candidate-fingerprint.json) |
| 2026-12-09 | 最終評分（`mvp-final-scores.json`）與 E3 | 核准：29/29、7/7、錯誤授權 0、✓3 △2；接受 Final Composite Evaluation；Organic Net Revenue 未標示非 GAAP 選甲（揭露限制，不改分）；E3 核准並保留 p0349 錯誤授權 | [覆核表](../experiments/scoring-framework/FINAL-REVIEW-SHEET.zh-TW.md)、[mvp-final-approval.json](../experiments/scoring-framework/mvp-final-approval.json) |
| 2026-12-09 | 獨立覆核後續 | BC-61、BC-62 的純 Python 修正暫緩，先做 Sol 語意覆核實驗；BC-57 依 Python 方案修正 | [評估](../experiments/independent-review-followup/ASSESSMENT.zh-TW.md) |
| 2026-12-09 | Sol 語意覆核實驗 | 核准（USD 1.50 上限、獨立帳本）；S05 改判拒絕；Golden 在執行前鎖定 | [實驗結果](../experiments/semantic-adjudication-pilot/RESULTS.zh-TW.md) |
| 2026-12-09 | B1 架構整合與 BC-57 修正 | 核准：沿用既有 Sol prompt，不採用 B2；F1、F3 交由 Sol；F3b 直接拒絕；Sol 不得推翻確定性否決 | [整合結果](../experiments/b1-integration/RESULTS.zh-TW.md) |
| 2026-12-09 | MDLZ 營收題 E2E 與凍結 | 核准單次 E2E（上限 USD 0.30），通過後凍結 `60da5a12`。E2E 完成、錯誤授權 0、USD 0.0108、新路由未觸發 | [E2E 結果](../experiments/b1-mdlz-revenue-e2e/RESULTS.zh-TW.md)、[freeze.json](../experiments/b1-integration/freeze.json) |
| 2026-12-10 | `60da5a12` 差異覆核結果 | 有條件通過，沒有阻擋項。收尾：修正語意實驗評分的跨平台行尾驗證；記錄覆核環境限制；保留既有 benchmark、Held-out 與版本對應限制 | [差異覆核資料包](../review-package-60da5a12/README-REVIEW.zh-TW.md) |
| 2026-12-10 | BC-63 與最小重構 | 先修正 BC-63；核准最小重構：正式程式改由 `scripts/s3_components/` 提供，不再依賴實驗目錄與家目錄，不改業務邏輯、Prompt、模型路由與檢索策略。發版候選 runtime 為 `382dd147`，發版前需再次確認 | [方案](../release-v1/REFACTOR-PROPOSAL.zh-TW.md)、[驗收結果](../experiments/s3-components-refactor/RESULTS.zh-TW.md) |
| 2026-12-10 | **正式發版核准** | 第三輪差異覆核（有條件通過）的收尾完成後核准發版：凍結 runtime `382dd147`、`s3/bc53-freeze` 快進合併至 main、建立 annotated tag `s3-mvp-v1`。保留獨立覆核的驗證限制：完整回歸、重播與保存輸出等價只有開發者實測，不屬於獨立驗證；本次發版不代表已完成 Linux CI 驗收。不修改核心邏輯、不新增實驗、不呼叫付費 API、不刪除歷史檔案 | [freeze.json](../experiments/s3-components-refactor/freeze.json)、[Release Summary](../release-v1/RELEASE-SUMMARY.zh-TW.md) |

## 獨立覆核

- **第一輪（HEAD `12d889f`，離線，ChatGPT）**：結論為「不是無條件通過」。
  - BC-57、BC-61、BC-62 各有反例，Claude 全部重現成立；保存輸出中都沒有實際發生。
  - BC-58 與凍結檢查通過。
  - 覆核環境缺少依賴，無法自行重跑 pytest。
  - 處理方式：B1 架構與 BC-57 修正，凍結為 `60da5a12`（[評估](../experiments/independent-review-followup/ASSESSMENT.zh-TW.md)）。
- **第二輪：`60da5a12` 差異覆核（2026-12-10，離線）**：結論為**有條件通過**，核心程式沒有新的阻擋項。
  - 範圍只限上一輪之後新增或修改的內容（[資料包說明](../review-package-60da5a12/README-REVIEW.zh-TW.md)），沒有重新審查整體架構。
  - 已核對：資料包完整性、runtime 指紋、6 個 runtime 檔案的差異、MDLZ 營收題 E2E 的保存結果、語意實驗重新計分、交付文件檢查。
  - **覆核環境的限制**：缺少 `langchain_openai`、`langgraph`、`openai` 等依賴，只成功執行部分測試（41 項通過）。**完整 330 項測試與歷史重播都還沒有獨立重現**；目前只有 Claude 在乾淨環境中的實測（330 通過、重播 0 筆改變）。
  - 條件一：語意實驗的 `score.py` 以 Windows 行尾鎖定 Golden 雜湊，在 LF 的 checkout 會驗證失敗。已改為先統一成 CRLF 再計算雜湊；Golden 標籤、鎖定檔、歷史評分與 runtime 都沒有修改。竄改 Golden 時仍會驗證失敗。
  - 評分本身（01–05、08、09）沒有被重新獨立評分，維持 Human-approved。
- **第三輪：`382dd147` 差異覆核（2026-12-10，離線，覆核 HEAD `f7c3e23`，Linux、Python 3.13.5）**：結論為**有條件通過**，核心程式沒有新的阻擋項，不需要重新開發分析邏輯。範圍只限 BC-63 與最小重構（[資料包說明](../review-package-382dd147/README-REVIEW.zh-TW.md)）。
  - **獨立驗證通過**（覆核者在自己的環境實際執行）：
    - 資料包 MANIFEST 908 筆 SHA-256 全部相符。
    - 從 bundle 獨立 clone：`fingerprint.py --check` 通過（71 個檔案，`382dd147be40`）；`derive.py --check` 通過（8 個模組與題庫，含 AST 比對）。
    - BC-63 的差異只有新增 `InvalidOperation` import；3 項新測試獨立執行 3/3 通過（未重跑「修正前會失敗」的負向驗證）。
    - `run_s3_mvp.py` 的匯入方式、`FINAL` 組成與題庫讀取方式的差異符合方案；`run_s3_one_click.py` 移除家目錄後備。靜態掃描指紋內 Python 的直接本地匯入，沒有發現未列入指紋的目標（不等於證明了所有動態依賴）。
    - 舊批次入口 `run_s3_full_selected_batch.main()` 的家目錄路徑受 `__main__` 保護，`evaluator_schema.py` 只匯入三個符號；不要求修改這個歷史入口。
    - 語意實驗重新計分：相同（48 次呼叫、歷史成本 USD 0.2673258、B1／B2 每輪 15/15），沒有新的模型呼叫。
    - `build.py --check`：9 個檔案、116 個數字、29 條主張（這是產物一致性，不是獨立的語意評分）。
    - `331364b..HEAD` 沒有變動評分框架、Held-out、最終 E2E、歷史凍結紀錄或 Benchmark 檔案；既有測試的差異沒有刪改任何斷言。
  - **只有開發者（Claude）的實測結果**，覆核者沒有獨立重跑：
    - 完整回歸 340/340（`regression.xml` 是實作者的紀錄）。
    - 138 筆歷史重播 0 筆改變。
    - LangGraph 保存輸出等價測試（SBUX、PEP、KO 共 5 組）與保存財報上的新舊解析器比對。
    - 只含 `src/`、`scripts/` 的副本可以匯入三個入口。
    - Windows 乾淨環境 CI（換家目錄）：293 通過、47 跳過、0 失敗；lint 通過。
  - **因環境依賴限制未能獨立重現**：
    - 覆核環境的套件索引沒有提供 `requirements-ci.txt` 指定的版本，安裝失敗，缺少 `langchain_openai`、`langgraph` 等依賴。
    - 沒有保存資料、換家目錄的部分 pytest：244 通過、33 跳過、2 失敗（缺 `langchain_openai`）、9 個收集錯誤（缺依賴）。這些失敗來自依賴缺少，不是程式缺陷，但**這不是 Linux CI 驗收**。
    - 有保存資料的完整執行逾時，沒有完成。
  - 條件（P2）：CI 提案的 `actions/checkout` 預設淺層 checkout，`fingerprint.py --check` 需要讀取凍結提交 `331364b`，會以 git exit 128 失敗。覆核者以 `git clone --depth 1` 重現，Claude 也在本機重現。已在 [ci.yml.proposed](../release-v1/ci.yml.proposed) 加上 `fetch-depth: 0`；runtime 沒有修改。
  - 文件確認：`PROJECT-IMPACT-REPORT.zh-TW.md` 刪除的附錄 B、C（14 行）是專案開發者在工作樹中的修改。Claude 列出刪除內容後，開發者回覆「提交刪除」，提交為 `f6a652a`。
  - **正式 CI 啟用時，必須實際確認 Windows 與 Linux Runner 都通過**，才能宣稱 CI 驗收完成。
"""
    docs["07-KNOWN-LIMITATIONS.zh-TW.md"] = """# 07｜Known Limitations

## 已修正、但需揭露的歷史錯誤

| 編號 | 問題 | 歷史影響 | 修正 |
| --- | --- | --- | --- |
| BC-61 | 範圍授權不比對會計口徑（歸母淨利 vs 含非控制權益的合併淨利） | **Held-out（`bb9bd377`）錯誤授權 1 次**，正式結果保留 | `1c7a5f6b` 起由 Python 否決；VZ 改為正確拒答（Regression Case） |
| BC-62 | 因果引言後的段落解釋的是另一個財務指標 | `1c7a5f6b` Development 錯誤授權 1 次（MDLZ 營收題） | `da2f8ed9` 起依文件結構由 Python 否決 |
| 覆核反例（BC-61、BC-62） | 歸母與不明口徑淨利混在同一段（F1）；引文寫出題目指標，但引言講的是另一個指標（F3）；多指標引言的段落（F3b） | 沒有實際發生（保存輸出暴露 0） | `60da5a12` 起：F1、F3 送 Sol 覆核，只有 Sol 確認才授權，失敗即拒絕；F3b 由 Python 拒絕 |
| 覆核反例（BC-57） | 非控制權益只出現在損益表時，仍以 NetIncomeLoss 起算對帳 | 沒有實際發生；數值本來就受「加總等於營業現金流」保護 | `60da5a12` 起：損益表有非控制權益時拒用 fallback，理由照實揭露 |
| BC-63 | `s3_debt.py` 的 `except (ValueError, InvalidOperation)` 沒有匯入 `InvalidOperation`（2026-12-10 由 lint 發現） | 長債交叉核對遇到非數字的 iXBRL 值（例如以破折號表示零）時，會以 NameError 中止整家公司的執行，不會產生錯誤數字；保存的 E2E 都沒有觸發 | `382dd147` 起：補上 import，改為跳過該值；新增 3 項回歸測試 |
| 家目錄路徑 | 正式程式從 `Path.home()/"Desktop/financial-analysis-agent"` 匯入實驗檔案；6 個測試也寫死這個路徑（2026-12-10 評估重構時發現） | 在其他機器、容器、CI 上無法載入，7 個測試檔在收集階段出錯；被匯入的檔案不在 runtime 指紋內。第二輪覆核只跑通 41 項很可能與此有關 | `382dd147` 起：正式程式改由 `scripts/s3_components/` 提供，不再引用 `docs/` 與家目錄 |

## 未解決的問題

| 編號 | 問題 | 影響 | 類別 |
| --- | --- | --- | --- |
| BC-59 | SHW 損益表沒有被辨識出來 | 4 筆數值無法取得；SHW 敘事題沒有入選 | 覆蓋 |
| BC-60 | 合併層原因句提到 segment，且沒有 Item 7 路徑時，會被拒絕 | 漏授權 1 次 | 覆蓋 |
| BC-58 | Sol 不從位置推論因果，擴充段落只有寫出指標名稱的才被授權 | MDLZ Q_OPI_001 為 △ | 覆蓋 |
| BC-56 | 公司層級標題清單不含〈Executive Summary〉 | UNP Q_OCF_001 為 △（漏 p0212） | 覆蓋 |
| BC-62 殘留 | Mini 的 `source_basis` 沒有營業利益選項；營收題標為 `net_sales` 時不送 Sol | 模型可能誤標，靠 Python 否決攔下 | 正確性（已有防線） |
| Non-GAAP 揭露 | 系統尚未保證所有非 GAAP 指標都附有性質標示。例：MDLZ 營收答案引用 Organic Net Revenue，數值與原因都沒有和 GAAP 營收混用，但答案沒有寫出 non-GAAP（原文以註腳標示） | 讀者需回到原文才知道指標性質；不影響原文支持、數值正確或歸因（專案開發者裁定，不改分、不另開開發任務） | 揭露完整性 |
| ORCL 調節 | 現金流量表的呈現值不明確 | ORCL Q_OCF_003 無法驗證 | 覆蓋 |
| F2（覆核） | BC-61 讀取損益表時沒有檢查 USD 單位 | 只用來比較同一張表上兩個數字是否相等；美國申報公司以 USD 申報，出錯時偏向拒絕 | 正確性（低風險） |
| F4（覆核） | 「調整後營業利益率」被標成調整後營業利益 | 標籤不準確，但結果一律為拒絕 | 審查說明準確度 |
| BC-40 | KO 長債勾稽有差額 | 標為 deferred | 覆蓋 |

## 沒有測到的部分

- **BC-62 否決的 E2E 觸發**：最終輪 Mini 沒有再提出 p0349，否決只由離線測試與 126 筆紀錄重播驗證（依專案開發者指示，不為重現模型錯誤而重跑）。
- **BC-62 的泛化**：8 份保存財報中只有 1 段因果引言（MDLZ p0347）。
- **無法重播的早期紀錄**：`final-answer-step5` 的 AAPL Q_REV_001、CAT Q_OCF_001 沒有保存財報，BC-62 重播無法涵蓋。
- **SHW 的部門範圍誤授權**：因為 BC-59，這項測試完全沒有執行。專案開發者已決定列為限制（D1 甲）。
- **BC-57 的 `ProfitLoss` 優先規則**：VZ 的現金流訊號沒有觸發，E2E 沒有測到，只有離線測試。
- **模型的非決定性**：每家每版只跑一次。MDLZ 營收題在不同次執行選了不同證據，沒有估計變異。
- **組合結果**：最終 runtime 的結果由 MDLZ（`da2f8ed9`）與其他四家（`1c7a5f6b`）組成。
- **凍結程式與評分證據的版本不同**：
  - 發版（`s3-mvp-v1`）凍結的程式是 `382dd147`（`60da5a12`＋BC-63＋最小重構），但 Benchmark 與評分的 E2E 證據仍來自 `da2f8ed9` 和 `1c7a5f6b`。
  - `60da5a12` 經 137 筆保存紀錄重播，授權、對帳與路由都沒有改變；另外只多跑了一次 MDLZ 營收題 E2E（通過）。
  - `382dd147` 沒有新的 E2E：以逐字複製與 AST 核對、SBUX／PEP／KO 共 5 組保存輸出等價重播、138 筆歷史重播證明與 `60da5a12` 行為相同。
- **完整測試與歷史重播的獨立重現**：第二輪（`60da5a12`）與第三輪（`382dd147`）差異覆核的環境都缺少依賴。第二輪只執行了 41 項測試；第三輪部分執行 244 項通過，有保存資料的完整執行逾時。完整回歸、歷史重播與 LangGraph 保存輸出等價只有 Claude 的實測結果。
- **CI 沒有保存資料**：保存的財報與模型輸出不在版本控制內，在 CI 上 47 項測試會跳過，包括 BC-57 的對帳測試、覆核反例 R5 與 LangGraph 保存輸出等價測試。乾淨環境 CI 只在 Windows 上由 Claude 實測過。第三輪覆核在 Linux 上只完成依賴不全的部分測試，**不是 Linux CI 驗收**；正式 CI 須實際確認 Windows 與 Linux Runner 都通過。
- **B1 新路由的真實模型觸發**：F1／F3 送 Sol 的路徑沒有真實 E2E 證據，只有不呼叫 API 的整合測試和 48 次 Sol 語意實驗（8 案 × 3 輪 × 2 方案）。MDLZ 營收題 E2E 沒有觸發，依指示不重跑。

## 合理拒答的邊界

- 財報沒有直接歸因時不作答，評為 N/A，例如 MDLZ、UNP 的淨利類題目。
- 系統不把營業利益的原因延伸到淨利或營收，也不做橋接推論。
- 有非控制權益而證據口徑無法確認時不作答（BC-61）。
- 證據只說明抵銷因素時，答案只能列出抵銷因素，並標明缺口，例如 MDLZ Q_OPI_001。
"""
    docs["08-CV-METRICS.zh-TW.md"] = f"""# 08｜CV-ready Verified Metrics

只列實測數字，每項都寫明分母與限制。**不可描述為系統整體準確率。** 所有數字均為 Human-approved；尚未完成獨立覆核。

- 在 5 家公司、FY2024→FY2025 的 10-K E2E 中，系統產出的財務數值 **{v(f'B.{F}.accuracy_of_available_values')} 與人工判準一致，錯誤數值 {v(f'B.{F}.wrong_values')}**，判準數值取得率 {v(f'B.{F}.availability_of_golden_values')}。
- 最終 runtime 的 Development 主張共 {parse(v(f'A.{F}.atomic_text_support_fully'))[1]} 個原子主張，全部被原文支持，並在題目要求的口徑與指標上被支持（{v(f'A.{F}.atomic_support_on_required_basis')}）；引用 ID 有效 {v(f'A.{F}.citation_validity')}。
- Development 3 家公司的敘事題，有效回答從 **2/5 → 5/5**（完整 {v(f'A.{F}.development.complete')}），錯誤授權 {v(f'A.{F}.development.false_auth')}。方法是修正技術漏答，沒有放寬授權規則。
- 在執行前凍結判準的 2 家 Held-out 公司，有效回答 **{v(f'A.{HR}.held_out.covered')}**，並有 **1 次會計口徑錯誤授權**。之後以 Python 會計口徑否決修正，修正後的 VZ 只作為 Regression Case，不重新宣稱為 Held-out 成果。
- 完整回歸 {v(f'D.{F}.regression')}。

**建議的履歷寫法**：「建立以原文 iXBRL 驗證與 Python 範圍授權為核心的財報分析 Agent。在 5 家公司的 E2E 中，產出的財務數值 {v(f'B.{F}.accuracy_of_available_values')} 與人工判準一致；以預先凍結的 Held-out 判準揭露泛化缺口與 1 次錯誤授權，並以決定性的會計口徑與財務指標否決規則修正。」
"""
    docs["09-README-SUMMARY.zh-TW.md"] = f"""# 09｜README Benchmark Summary

**S3 MVP v1**（最終 runtime `da2f8ed9`，2026-12-09，Human-approved；Held-out 正式結果為 `bb9bd377`；尚未完成獨立覆核）

| | Development（3 家），`da2f8ed9` | Held-out（2 家），`bb9bd377` |
| --- | --- | --- |
| 財務數值（已取得數值正確 / 判準取得） | {v(f'B.{HR}.development.accuracy')} · {v(f'B.{HR}.development.availability')} | {v(f'B.{HR}.held_out.accuracy')} · {v(f'B.{HR}.held_out.availability')} |
| 敘事題有效回答（✓＋△） | {v(f'A.{F}.development.covered')}（✓ {v(f'A.{F}.development.complete')}） | {v(f'A.{HR}.held_out.covered')} |
| 錯誤授權 | {v(f'A.{F}.development.false_auth')} | {v(f'A.{HR}.held_out.false_auth')}（會計口徑，已於後續版本修正） |

- 最終 runtime 的財務數值 {v(f'B.{F}.accuracy_of_available_values')}，錯誤 {v(f'B.{F}.wrong_values')}；與 `bb9bd377` 相同。
- 引用 ID 有效 {v(f'A.{F}.citation_validity')}；原子主張被原文支持 {v(f'A.{F}.atomic_text_support_fully')}，在要求口徑與指標上被支持 {v(f'A.{F}.atomic_support_on_required_basis')}。
- 樣本很小，每家只跑一次，只有一位人工評分者。限制見 [Known Limitations](07-KNOWN-LIMITATIONS.zh-TW.md)。商業效率：Not Evaluated。

[Scorecard](01-FINAL-SCORECARD.zh-TW.md) · [Before/After](03-BEFORE-AFTER.zh-TW.md) · [JSON](04-benchmark.json)
"""
    return docs


def main():
    data = build()
    files = {"04-benchmark.json": json.dumps(data, indent=2, ensure_ascii=False) + "\n", **render(data)}
    check = "--check" in sys.argv
    for name, text in files.items():
        path = HERE / name
        if check:
            assert path.read_text(encoding="utf-8") == text, f"{name} differs from build output"
        else:
            path.write_text(text, encoding="utf-8")
    print("checked" if check else "built", len(files), "files;", len(data["metrics"]), "metrics;", len(data["claims"]), "claims")


if __name__ == "__main__":
    main()
