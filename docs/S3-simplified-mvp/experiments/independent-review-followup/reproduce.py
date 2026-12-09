"""Reproduce the independent reviewer's counterexamples for BC-57, BC-61 and BC-62, and measure exposure in saved outputs.

Offline; no API calls; no runtime file is changed. Writes reproduce.json.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import run_s3_mvp as app  # noqa: E402
from s3_accounting_basis import basis_check, named_bases  # noqa: E402
from s3_metric_alignment import governance, metric_check, metrics_named, lead_sentence  # noqa: E402
from s3_context_expansion import is_trigger  # noqa: E402
from s3_reconciliation import reconciliation  # noqa: E402

out = {}

# ---- BC-61: parent + unqualified mixed quote ------------------------------------------------------------------
q = "Net income attributable to Verizon rose, while net income declined."
nci = {"status": "nci_present", "periods": {}}
role, reason, chk = basis_check("direct", q, [], nci)
out["bc61_mixed_quote"] = {"quote": q, "named": sorted(named_bases(q)), "role_after": role, "reason": reason,
                           "result": chk["result"], "reproduced": role == "direct"}
# Exposure: every saved net-income authorization whose quote names parent together with an unqualified net income.
exposure = []
for f in sorted(EX.glob("**/Q_NET_001.json")) + sorted(EX.glob("**/Q_NPM_001.json")):
    try:
        r = json.loads(f.read_bytes())
    except ValueError:
        continue
    for e in (r.get("scope_authorization") or []) if isinstance(r, dict) else []:
        kinds = named_bases(e.get("quote") or "")
        if "parent" in kinds and "unqualified" in kinds:
            exposure.append({"record": f.relative_to(EX).as_posix(), "id": e["id"], "role": e["role"], "kinds": sorted(kinds)})
out["bc61_mixed_quote_saved_exposure"] = exposure

# ---- BC-61: unit check -----------------------------------------------------------------------------------------
src = (ROOT / "scripts/s3_accounting_basis.py").read_text(encoding="utf-8")
out["bc61_unit_check_present"] = "unitref" in src.lower()

# ---- BC-62 (a): adjusted operating income margin ----------------------------------------------------------------
lead_a = "Adjusted Operating Income margin decreased from 16.2% to 13.2% due to the following:"
docs_a = [{"id": "a", "text": lead_a, "section_path": ["MD&A"]}, {"id": "b", "text": "Higher raw material costs.", "section_path": ["MD&A"]}]
gov_a = governance(docs_a)
out["bc62_adjusted_margin"] = {
    "metrics_named": metrics_named(lead_a), "is_trigger": is_trigger(docs_a[0]),
    "by_question": {qid: metric_check("direct", qid, "b", "Higher raw material costs.", gov_a)[:2]
                    for qid in ("Q_OPM_001", "Q_OPI_001", "Q_REV_001")}}
# ---- BC-62 (b): quote names the question metric but explains the lead-in metric ---------------------------------
lead_b = "Operating income decreased $2,797 million due to the following:"
quote_b = "Higher revenue increased operating income."
docs_b = [{"id": "a", "text": lead_b, "section_path": ["MD&A"]}, {"id": "b", "text": quote_b, "section_path": ["MD&A"]}]
role, reason, chk = metric_check("direct", "Q_REV_001", "b", quote_b, governance(docs_b))
out["bc62_quote_names_target"] = {"quote": quote_b, "role_after": role, "reason": reason, "basis": chk["basis"],
                                  "reproduced": role == "direct"}
# Exposure: every lead-in in the saved filings, its metrics, and any saved governed authorization kept only because
# the quote itself names the question metric while the lead-in names a different one.
leads, kept = [], []
seen = set()
for html in sorted(EX.glob("**/live*/*.html")):
    if html.name.endswith("prior-10k.html"):
        continue
    folder = html.parent
    st = folder / "structured.json"
    if not st.exists():
        continue
    raw = html.read_bytes()
    key = hash(raw)
    if key in seen:
        continue
    seen.add(key)
    docs = app.paragraphs(raw.decode("utf-8-sig"), json.loads(st.read_bytes())["filing"])
    for d in docs:
        if is_trigger(d):
            s = lead_sentence(d["text"])
            leads.append({"filing": folder.relative_to(EX).as_posix(), "id": d["id"], "metrics": metrics_named(s),
                          "adjusted_margin_text": bool(re.search(r"adjusted operating (income|profit) margin", s, re.I)),
                          "sentence": s[:160]})
replay = json.loads((EX / "bc62-metric-alignment/replay.json").read_bytes())
for c in replay["checked"]:
    if c["check"]["basis"] == "quote_names_question_metric" and c["check"]["question_metric"] not in c["check"]["lead_in_metrics"]:
        kept.append(c)
out["bc62_saved_leads"] = leads
out["bc62_saved_kept_only_by_quote"] = kept

# ---- BC-57: NCI that appears only in the income statement -------------------------------------------------------
spec = importlib.util.spec_from_file_location("structured_proto", EX / "stage7-costco-holdout/prototype.py")
structured = importlib.util.module_from_spec(spec); spec.loader.exec_module(structured)
run = EX / "three-company-bc56-e2e/live-UNP"
html = (EX / "three-company-golden-preflight/sources/UNP.html").read_bytes().decode("utf-8-sig")
filing = json.loads((run / "structured.json").read_bytes())["filing"]
base = reconciliation(html, filing, "2025-12-31", 100885, structured)
# Inject one NCI fact into the income statement only: retag the income-statement "Income taxes" fact for 2025.
from bs4 import BeautifulSoup  # noqa: E402
soup = BeautifulSoup(html, "html.parser")
_, matches = structured.find_statements(soup)
tables = soup.find_all("table")
income = tables[matches["income"][0] - 1]
tag = next(t for t in income.find_all("ix:nonfraction") if "incometax" in t.get("name", "").lower())
pattern = re.compile(r'(<ix:nonFraction[^>]*\bid="' + re.escape(tag["id"]) + r'"[^>]*>)')
orig, = pattern.findall(html)
mutated = html.replace(orig, re.sub(r'name="[^"]+"', 'name="us-gaap:NetIncomeLossAttributableToNoncontrollingInterest"', orig))
after = reconciliation(mutated, filing, "2025-12-31", 100885, structured)
out["bc57_nci_only_in_income_statement"] = {
    "baseline": {"status": base["status"], "start_concept": base.get("start_concept")},
    "mutated": {"status": after["status"], "start_concept": after.get("start_concept"),
                "rows": len(after.get("rows") or []), "residual_zero": after.get("status") == "verified"},
    "reproduced": after["status"] == "verified" and bool(after.get("start_concept"))}
# Exposure: which saved filings use the fallback, and what the income statement says about NCI.
fallback = []
for st in sorted(EX.glob("**/live*/structured.json")):
    s = json.loads(st.read_bytes())
    rec = s.get("reconciliation") or (s.get("company") or {}).get("reconciliation")
    q3 = st.parent / "Q_OCF_003.json"
    rq = json.loads(q3.read_bytes()) if q3.exists() else {}
    r = rq.get("reconciliation") or rec or {}
    if r.get("start_concept"):
        fallback.append({"run": st.parent.relative_to(EX).as_posix(), "status": r.get("status"),
                         "income_statement_basis": (s.get("income_statement_basis") or {}).get("status")})
out["bc57_saved_fallback_uses"] = fallback

(HERE / "reproduce.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k not in ("bc62_saved_leads",)}, ensure_ascii=False, default=str)[:4000])
print("leads:", [(l["filing"], l["id"][-5:], l["metrics"]) for l in leads])
