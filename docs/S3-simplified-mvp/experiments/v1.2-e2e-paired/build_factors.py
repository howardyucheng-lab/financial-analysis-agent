"""Build the frozen factor definitions for the paired A/F evaluation (developer-approved framework, 2026-12-15).

scope:  consolidated = explains the consolidated metric; segment = explains one segment only (contextual for the question)
kind:   causal = explains the year-over-year change; contextual = level or background, not a change driver
Each factor is counted once per answer however many paragraphs support it; one paragraph may support several factors.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = HERE.parent / "v1.2-retrieval-granularity/fresh2/labels.fresh2.frozen.json"


def c(f, *p): return {"factor": f, "scope": "consolidated", "kind": "causal", "paragraphs": list(p)}
def s(f, *p): return {"factor": f, "scope": "segment", "kind": "contextual", "paragraphs": list(p)}
def x(f, *p): return {"factor": f, "scope": "consolidated", "kind": "contextual", "paragraphs": list(p)}


FACTORS = {
 "RTX/Q_REV_001": [
  c("Pratt & Whitney organic sales growth", "p0266"), c("Collins organic sales growth", "p0266"),
  c("Raytheon organic sales growth", "p0266"), c("Divestitures reduced net sales", "p0267"),
  c("Growth in external products and services sales", "p0273", "p0274"), c("Higher eliminations and other net sales", "p0396"),
  s("Pratt & Whitney: commercial aftermarket, OEM and military volume", "p0370"),
  s("Collins: commercial aftermarket, defense and OEM volume", "p0358"), s("Collins: divested businesses", "p0360"),
  s("Raytheon: program volume (Patriot, NASAMS, LTAMDS, naval)", "p0382"),
  s("Raytheon: absence of 2024 contract termination charge in other sales", "p0383"), s("Raytheon: divested business", "p0386")],
 "RTX/Q_OPI_001": [
  c("Segment organic operating performance", "p0305"), c("Gains on sale of businesses", "p0305", "p0303"),
  c("Absence of 2024 charges", "p0305", "p0283", "p0398"), c("Volume-driven increase in cost of sales", "p0282", "p0289", "p0290"),
  c("Higher SG&A", "p0299"), c("Research and development changes", "p0295", "p0297"), c("FAS/CAS operating adjustment", "p0405"),
  s("Collins: aftermarket volume offset by tariffs and OEM mix", "p0359"), s("Collins: gain on divestiture", "p0361"),
  s("Collins: restructuring costs", "p0362"), s("Pratt & Whitney: aftermarket and military volume offset by costs", "p0371"),
  s("Pratt & Whitney: smaller customer bankruptcy charge", "p0372"), s("Raytheon: EAC adjustments, mix and volume", "p0384", "p0385", "p0346"),
  s("Raytheon: absence of 2024 charge in other operating profit", "p0387")],
 "RTX/Q_NET_001": [c("Higher operating profit", "p0305"), c("Pension settlement charge", "p0308"),
  c("Lower interest expense from debt repayments", "p0311"), c("Lower FDII tax benefit at an unchanged rate", "p0313")],
 "RTX/Q_OCF_001": [c("Higher net income from segment performance", "p0422"), c("Payables and accrued liabilities timing", "p0422"),
  c("Lower inventory growth", "p0422"), c("Higher accounts receivable (offset)", "p0422"), c("Less factoring", "p0423")],
 "RTX/Q_INT_001": [c("Debt repayments", "p0311")],
 "DVN/Q_REV_001": [c("Higher volumes (Grayson Mill, Delaware Basin)", "p0287"), c("Lower realized prices net of hedges", "p0289")],
 "DVN/Q_OPI_001": [c("Higher volumes", "p0287"), c("Lower realized prices", "p0289"), c("Higher production expenses", "p0292"),
  c("Higher DD&A", "p0294"), c("Lower G&A per BOE", "p0296")],
 "DVN/Q_NET_001": [c("Higher volumes", "p0287"), c("Lower realized prices", "p0289"), c("Higher production expenses", "p0292"),
  c("Higher DD&A", "p0294"), c("Lower G&A per BOE", "p0296"), c("Gain on sale of Matterhorn", "p0299")],
 "DVN/Q_OCF_001": [x("Current-year operating cash flow level and its contributors (not a change driver)", "p0281")],
 "DVN/Q_INT_001": [c("2024 debt issued for Grayson Mill and 2025 early redemption", "p0300")],
 "CF/Q_REV_001": [c("Higher average selling prices", "p0364", "p0410", "p0411"), c("Higher sales volume", "p0365", "p0410", "p0412"),
  s("Ammonia: volume and price", "p0448", "p0449"), s("Granular urea: price up, volume down", "p0456"),
  s("UAN: price and volume", "p0463"), s("AN: price up, volume down", "p0471"), s("Other segment: price", "p0481")],
 "CF/Q_OPI_001": [c("Higher selling prices raised gross margin", "p0380"), c("Higher natural gas costs", "p0372", "p0380", "p0415", "p0416"),
  c("Unrealized derivative loss versus prior-year gain", "p0415"), c("Higher SG&A", "p0418"), c("Higher other operating income", "p0423"),
  c("Asset impairments (Yazoo City, electrolyzer)", "p0377", "p0378"),
  s("Ammonia gross margin", "p0451"), s("Granular urea gross margin", "p0458"), s("UAN gross margin", "p0465"),
  s("AN gross margin", "p0473"), s("Other segment gross margin", "p0483")],
 "CF/Q_NET_001": [c("Higher gross margin", "p0379", "p0380"), c("Higher income tax provision", "p0379", "p0434"),
  c("Higher noncontrolling interests", "p0379", "p0438"), c("Higher net interest expense", "p0379", "p0430", "p0432"),
  c("Asset impairment", "p0379"), c("Higher equity earnings of PLNL", "p0426")],
 "CF/Q_OCF_001": [c("Higher gross margin", "p0548"), c("Less favourable working capital", "p0548")],
 "CF/Q_INT_001": [c("Absence of 2024 Canadian interest relief", "p0430"), c("More notes outstanding around the refinancing", "p0430")],
}

RULES = [
 "A factor is credited only when the final answer states it correctly AND at least one cited evidence item actually supports it (checked against the cited text); authorization by the system alone earns nothing.",
 "Each factor counts at most once per answer, however many paragraphs support it or are cited.",
 "One paragraph may support several factors when its text explicitly states each of them.",
 "Equivalent evidence: a cited authorized passage that is not in the factor's paragraph list may earn the factor if its own text states the same explanation for the same metric and period.",
 "Consolidated causal coverage and segment contextual coverage are reported separately; consolidated contextual factors (level, not change) are reported as contextual.",
 "A segment-only disclosure never earns a consolidated factor unless the cited evidence itself links it to the consolidated metric.",
 "Questions without positives (OPM, INV for all three companies) are scored only on evidence-insufficiency handling.",
]

if __name__ == "__main__":
    labels = json.loads(LABELS.read_text(encoding="utf-8"))["labels"]
    for k, fs in FACTORS.items():
        t, q = k.split("/")
        pos = set(labels[t][q]["Direct"] + labels[t][q]["Partial"])
        used = {p for f in fs for p in f["paragraphs"]}
        assert used == pos, (k, used ^ pos)
    n = lambda scope, kind: sum(f["scope"] == scope and f["kind"] == kind for fs in FACTORS.values() for f in fs)  # noqa: E731
    doc = {"status": "frozen 2026-12-15 after developer approval of the framework",
           "limitation": "Factor list drafted by Claude from Claude-proposed, developer-approved labels; not independently verified. Not independently validated human ground truth.",
           "labels_sha256": hashlib.sha256(LABELS.read_bytes()).hexdigest(),
           "counts": {"consolidated_causal": n("consolidated", "causal"), "consolidated_contextual": n("consolidated", "contextual"),
                      "segment_contextual": n("segment", "contextual")},
           "questions_without_positives": ["RTX/Q_OPM_001", "RTX/Q_INV_001", "DVN/Q_OPM_001", "DVN/Q_INV_001", "CF/Q_OPM_001", "CF/Q_INV_001"],
           "scoring_rules": RULES, "factors": FACTORS}
    (HERE / "factors.frozen.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print(doc["counts"], hashlib.sha256((HERE / "factors.frozen.json").read_bytes()).hexdigest()[:12])
