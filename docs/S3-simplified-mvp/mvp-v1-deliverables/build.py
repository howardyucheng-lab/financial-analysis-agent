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
}
PERIODS = {"MDLZ": "FY2024→FY2025 (2025-12-31)", "UNP": "FY2024→FY2025 (2025-12-31)",
           "ORCL": "FY2024→FY2025 (2025-05-31)", "SHW": "FY2024→FY2025 (2025-12-31)", "VZ": "FY2024→FY2025 (2025-12-31)"}
DEV, HELD = ["MDLZ", "UNP", "ORCL"], ["SHW", "VZ"]
LIM_SAMPLE = "Small sample; single run per company; one human rater. Not an overall system accuracy rate."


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
            "output": f"docs/S3-simplified-mvp/experiments/{r['folder']}", "approval": status,
            "benchmark": benchmark, "limitations": limitations, "note": note}


def ranks(run, ticker, qid):
    rec = read(EX / RUNS[run]["folder"] / f"live-{ticker}" / f"{qid}.json")
    top = {x["id"]: x["rank"] for x in rec.get("top15_scores") or []}
    cands = [c["id"] for c in rec.get("candidates") or []]
    return top, cands


def citation_records(approved):
    out = []
    for run, r in approved["runs"].items():
        for c in r["claims"]:
            rec = read(EX / RUNS[run]["folder"] / f"live-{c['company']}" / f"{c['question']}.json")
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
                        "approval": "Human-approved 2026-12-09 (approval package A/B)"})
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
        path = EX / RUNS[run]["folder"] / f"live-{t}" / f"{q}.json"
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
    summary = read(EX / "final-e2e/summary.json")
    reg = ET.parse(HERE / "regression-final.xml").getroot().find("testsuite").attrib
    H = "Human-approved 2026-12-09"
    M = []
    for run, r in approved["runs"].items():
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
    data = {"title": "S3 MVP v1 Benchmark", "generated_by": "mvp-v1-deliverables/build.py",
            "sources": ["experiments/scoring-framework/approved-scores.json", "experiments/scoring-framework/baseline-rescore.json",
                        "experiments/scoring-framework/final-scores.json", "experiments/final-e2e/summary.json"],
            "approval": approved["approval_text"], "methodology": "experiments/scoring-framework/METHODOLOGY.zh-TW.md (v1.1)",
            "benchmarks": {"development": DEV, "regression": ["SBUX", "PEP", "KO", "pytest suite"], "held_out": HELD,
                           "commercial_efficiency": "Not Evaluated"},
            "metrics": M, "claims": citation_records(approved), "retrieval_detail": ret,
            "questions": {run: r["questions"] for run, r in approved["runs"].items()},
            "changes": approved["changes"]}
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
    F = "bb9bd377"
    docs = {}
    std = "所有數字都附分子、分母、runtime 與輸出位置，詳見 [04-benchmark.json](04-benchmark.json)。樣本小，每家公司只跑一次，**不代表系統整體準確率**。"
    docs["01-FINAL-SCORECARD.zh-TW.md"] = f"""# 01｜S3 MVP v1 Final Benchmark Scorecard

Runtime `bb9bd377…`（freeze commit `b381786`），2026-12-09，**Human-approved**。{std}

## A. 品質

| 指標 | Development（MDLZ、UNP、ORCL） | Held-out（SHW、VZ） | 單位 |
| --- | --- | --- | --- |
| 完整回答（✓） | {v(f'A.{F}.development.complete')} | {v(f'A.{F}.held_out.complete')} | 敘事題，N/A 不計入 |
| 部分回答（△） | {v(f'A.{F}.development.partial')} | {v(f'A.{F}.held_out.partial')} | 敘事題 |
| 有效回答覆蓋（✓＋△） | **{v(f'A.{F}.development.covered')}** | **{v(f'A.{F}.held_out.covered')}** | 敘事題 |
| 錯誤授權 | **{v(f'A.{F}.development.false_auth')}** | **{v(f'A.{F}.held_out.false_auth')}**（BC-61，會計口徑） | 次 |
| 漏授權 | {v(f'A.{F}.development.missed_auth')} | {v(f'A.{F}.held_out.missed_auth')}（BC-60） | 次 |
| 客觀題 | 6/6 | 4/4 | 題 |

Held-out 另有 1 題（VZ Q_NET_001）生成了回答，但會計口徑錯誤，評為 ✗。

**引用與主張（最終版 5 條主張）**

| 指標 | 結果 | 單位 |
| --- | --- | --- |
| 原子主張被原文支持 | {v(f'A.{F}.atomic_text_support_fully')} | 原子主張 |
| 原子主張在題目要求的口徑上被支持 | {v(f'A.{F}.atomic_support_on_required_basis')} | 原子主張 |
| Citation Validity | {v(f'A.{F}.citation_validity')} | 引用 |
| Citation Entailment（句子事實） | {v(f'A.{F}.citation_entailment_sentence')} | 引用 |
| Citation Entailment（要求口徑） | {v(f'A.{F}.citation_entailment_required_basis')} | 引用 |
| Citation Completeness | {v(f'A.{F}.citation_completeness')} | 主張 |
| Claim Faithfulness（對原文） | {v(f'A.{F}.claim_faithfulness_to_source')} | 主張 |
| Accounting Basis Alignment | {v(f'A.{F}.accounting_basis_alignment')} | 主張 |

## B. 財務數值

| 指標 | 結果 |
| --- | --- |
| 已取得數值正確率 | **{v(f'B.{F}.accuracy_of_available_values')}** |
| 判準數值取得率 | {v(f'B.{F}.availability_of_golden_values')} |
| 未取得數值 | {v(f'B.{F}.unavailable_values')}（SHW 營收、淨利各兩期，BC-59） |
| 錯誤數值 | **{v(f'B.{F}.wrong_values')}** |
| Development 訊號判定與前兩版一致 | {v(f'B.{F}.signal_regression')} |
| 結構化 OCF 調節（6 份保存財報，離線） | {v(f'B.{F}.reconciliation')}（BC-57 前為 1/6） |

## C. 檢索與覆蓋

| 指標 | 結果 |
| --- | --- |
| 判準 Direct／Partial 段落進入 Top 15（入選題目） | {v(f'C.{F}.inclusive_recall15')} |
| MDLZ Q_OPI_001 原因段落進入候選 | {v(f'C.{F}.mdlz_opi_candidates')}（BC-58 前為 1/3） |

## D. 系統

| 指標 | 結果 |
| --- | --- |
| 五家 API 成本估算 | USD {v(f'D.{F}.total_cost')}（帳本估算，非帳單） |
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

三個 runtime 共 {len(rows)} 條主張，逐主張、逐引用、逐原子主張評分。評分時核對原始財報，不依賴模型的自評結果。{std}

**錨點說明**：原表列的引用有 iXBRL 錨點（`#f-NNN`）。MD&A 段落沒有原生錨點，以段落 ID（`{{accession}}-live-pNNNN`）加上 section_path 定位，可以用保存的 `*-passages.json` 或解析器重現。

| Runtime | 主張 | 原子主張（原文支持） | 原子主張（要求口徑） | Validity | Entailment（句子） | Entailment（口徑） | 口徑一致 |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "".join(f"| {run} | {sum(c['runtime'] == run for c in rows)} | {v(f'A.{run}.atomic_text_support_fully')} | {v(f'A.{run}.atomic_support_on_required_basis')} | "
              f"{v(f'A.{run}.citation_validity')} | {v(f'A.{run}.citation_entailment_sentence')} | {v(f'A.{run}.citation_entailment_required_basis')} | "
              f"{v(f'A.{run}.accounting_basis_alignment')} |\n" for run in RUNS) + body
    docs["03-BEFORE-AFTER.zh-TW.md"] = f"""# 03｜Before / After Comparison（Development：MDLZ、UNP、ORCL）

同樣的公司、題目、財務期間與判準，三個版本都用方法論 v1.1 重新評分。{std}

| 項目 | ddeed15d | ac22c780 | bb9bd377（最終） |
| --- | --- | --- | --- |
| 引用 Validity | {v('A.ddeed15d.citation_validity')} | {v('A.ac22c780.citation_validity')} | {v('A.bb9bd377.citation_validity')}（含 Held-out 1 條） |
| 原子主張在要求口徑上被支持 | {v('A.ddeed15d.atomic_support_on_required_basis')} | {v('A.ac22c780.atomic_support_on_required_basis')} | {v('A.bb9bd377.atomic_support_on_required_basis')}（含 Held-out） |
| 主張忠實度 | {v('A.ddeed15d.claim_faithfulness_to_source')} | {v('A.ac22c780.claim_faithfulness_to_source')} | {v('A.bb9bd377.claim_faithfulness_to_source')} |
| 錯誤授權（Development） | {v('A.ddeed15d.development.false_auth')} | {v('A.ac22c780.development.false_auth')} | {v('A.bb9bd377.development.false_auth')} |
| 漏授權（Development） | {v('A.ddeed15d.development.missed_auth')} | {v('A.ac22c780.development.missed_auth')} | {v('A.bb9bd377.development.missed_auth')} |
| 完整回答（✓） | {v('A.ddeed15d.development.complete')} | {v('A.ac22c780.development.complete')} | {v('A.bb9bd377.development.complete')} |
| 有效回答覆蓋（✓＋△） | {v('A.ddeed15d.development.covered')} | {v('A.ac22c780.development.covered')} | **{v('A.bb9bd377.development.covered')}** |
| 判準段落進入 Top 15 | {v('C.ddeed15d.inclusive_recall15')} | {v('C.ac22c780.inclusive_recall15')} | {v('C.bb9bd377.inclusive_recall15')}（含 Held-out） |
| MDLZ Q_OPI_001 原因段落進入候選 | {v('C.ddeed15d.mdlz_opi_candidates')} | {v('C.ac22c780.mdlz_opi_candidates')} | {v('C.bb9bd377.mdlz_opi_candidates')} |
| API 成本（三家） | USD {v('D.ddeed15d.total_cost')} | USD {v('D.ac22c780.total_cost')} | USD {v('D.bb9bd377.dev_cost')} |

- **覆蓋率改善**：Development 有效回答從 2/5 → 3/5 → 5/5，分別是 40%、60%、100%，各提升 20 與 40 個百分點。分母只有 5 題，請依分子與分母解讀。
- **修正的技術漏答（3 項）**：
  - UNP Q_OCF_001 漏授權，由 BC-56 修正。
  - UNP Q_OCF_003 結構化調節，由 BC-57 修正。
  - MDLZ Q_OPI_001 候選缺漏，由 BC-58 修正，但只有部分授權。
- **結構化調節**：6 份保存財報的離線成功率從 1/6 提升到 2/6，E2E 中的 UNP 從 ✗ 變成 ✓。
- **新增主張都已重新評分**，沒有沿用前一版的正確率。
"""
    docs["05-METHODOLOGY.zh-TW.md"] = f"""# 05｜Benchmark Methodology

完整定義見 [方法論 v1.1](../experiments/scoring-framework/METHODOLOGY.zh-TW.md)，修改紀錄見 [SCORING-CHANGELOG](../experiments/scoring-framework/SCORING-CHANGELOG.zh-TW.md)。本頁只整理樣本與分母。

| Benchmark | 公司 | 期間 | 判準 | 能證明什麼 |
| --- | --- | --- | --- | --- |
| Development | MDLZ、UNP、ORCL | FY2024→FY2025 | 三家 Golden，人工核准 | 修正是否有效；**不能證明泛化** |
| Regression | SBUX、PEP、KO 重播＋pytest | 各自保存的財報 | 保存輸出逐位元比對 | 修正沒有破壞既有行為 |
| Held-out | SHW、VZ | FY2024→FY2025 | 執行前凍結（`approval.json`） | 有限的泛化證據（2 家） |
| 商業效率 | — | — | — | **Not Evaluated** |

**分母**
- 敘事題：入選題目扣掉 N/A。N/A 的條件是判準確認財報沒有直接揭露，而且系統也不作答。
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

## 獨立覆核

**尚未完成**。BC-57、BC-58、評分框架與交付文件都是由 Claude 實作並自我檢查。覆核範圍與檢查清單見 [REVIEW-REQUEST](REVIEW-REQUEST.zh-TW.md)，完成後在此補上結果。
"""
    docs["07-KNOWN-LIMITATIONS.zh-TW.md"] = """# 07｜Known Limitations

## 未解決的問題

| 編號 | 問題 | 影響 | 類別 |
| --- | --- | --- | --- |
| BC-61 | 範圍授權不比對會計口徑（歸母淨利 vs 含非控制權益的合併淨利） | **Held-out 錯誤授權 1 次** | 正確性 |
| BC-59 | SHW 損益表沒有被辨識出來 | 4 筆數值無法取得；SHW 敘事題沒有入選 | 覆蓋 |
| BC-60 | 合併層原因句提到 segment，且沒有 Item 7 路徑時，會被拒絕 | 漏授權 1 次 | 覆蓋 |
| BC-58 | Sol 不從位置推論因果，擴充段落只有寫出指標名稱的才被授權 | MDLZ Q_OPI_001 為 △ | 覆蓋 |
| BC-56 | 公司層級標題清單不含〈Executive Summary〉 | UNP Q_OCF_001 為 △（漏 p0212） | 覆蓋 |
| ORCL 調節 | 現金流量表的呈現值不明確 | ORCL Q_OCF_003 無法驗證 | 覆蓋 |
| BC-40 | KO 長債勾稽有差額 | 標為 deferred | 覆蓋 |

## 沒有測到的部分

- **SHW 的部門範圍誤授權**：因為 BC-59，這項測試完全沒有執行。專案開發者已決定列為限制（D1 甲）。
- **BC-57 的 `ProfitLoss` 優先規則**：VZ 的現金流訊號沒有觸發，E2E 沒有測到，只有離線測試。
- **模型的非決定性**：每家只跑一次，沒有估計變異。

## 合理拒答的邊界

- 財報沒有直接歸因時不作答，評為 N/A，例如 MDLZ、UNP 的淨利類題目。
- 系統不把營業利益的原因延伸到淨利，也不做橋接推論。
- 證據只說明抵銷因素時，答案只能列出抵銷因素，並標明缺口，例如 MDLZ Q_OPI_001。
"""
    docs["08-CV-METRICS.zh-TW.md"] = f"""# 08｜CV-ready Verified Metrics

只列 Human-approved 的實測數字，每項都寫明分母與限制。**不可描述為系統整體準確率。**

- 在 5 家公司、FY2024→FY2025 的 10-K E2E 中，系統產出的財務數值 **{v(f'B.{F}.accuracy_of_available_values')} 與人工判準一致，錯誤數值 0**。判準數值取得率 {v(f'B.{F}.availability_of_golden_values')}。runtime `bb9bd377`。
- 最終版的 5 條主張共 {parse(v(f'A.{F}.atomic_text_support_fully'))[1]} 個原子主張，全部被原文支持，引用 ID 有效 {v(f'A.{F}.citation_validity')}。以題目要求的會計口徑計算，原子主張支持 {v(f'A.{F}.atomic_support_on_required_basis')}，有 1 條主張口徑錯誤。
- Development 3 家公司的敘事題，有效回答從 **2/5 → 5/5**（完整 3/5、部分 2/5），錯誤授權維持 0。方法是修正 3 項技術漏答，沒有放寬授權規則。
- 在執行前凍結判準的 2 家 Held-out 公司，有效回答 **0/4**。揭露 3 個新問題，包括 1 次會計口徑錯誤授權，都照實記錄，沒有排除。
- 五家 E2E 的 API 成本估算約 USD {v(f'D.{F}.total_cost')}，完整回歸 {v(f'D.{F}.regression')}。

**建議的履歷寫法**：「建立以原文 iXBRL 驗證與 Python 範圍授權為核心的財報分析 Agent。在 5 家公司的 E2E 中，產出的財務數值 54/54 與人工判準一致；並以預先登記與 Held-out 判準揭露泛化缺口。」
"""
    docs["09-README-SUMMARY.zh-TW.md"] = f"""# 09｜README Benchmark Summary

**S3 MVP v1**（runtime `bb9bd377`，2026-12-09，Human-approved）

| | Development（3 家） | Held-out（2 家） |
| --- | --- | --- |
| 財務數值（已取得數值正確 / 判準取得） | {v(f'B.{F}.development.accuracy')} · {v(f'B.{F}.development.availability')} | {v(f'B.{F}.held_out.accuracy')} · {v(f'B.{F}.held_out.availability')} |
| 敘事題有效回答（✓＋△） | {v(f'A.{F}.development.covered')}（✓ {v(f'A.{F}.development.complete')}） | {v(f'A.{F}.held_out.covered')} |
| 錯誤授權 | {v(f'A.{F}.development.false_auth')} | {v(f'A.{F}.held_out.false_auth')}（會計口徑） |

- 引用 ID 有效 {v(f'A.{F}.citation_validity')}；原子主張被原文支持 {v(f'A.{F}.atomic_text_support_fully')}，在要求口徑上被支持 {v(f'A.{F}.atomic_support_on_required_basis')}。
- 樣本很小，每家只跑一次，只有一位人工評分者。Held-out 揭露的問題見 [Known Limitations](07-KNOWN-LIMITATIONS.zh-TW.md)。商業效率：Not Evaluated。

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
