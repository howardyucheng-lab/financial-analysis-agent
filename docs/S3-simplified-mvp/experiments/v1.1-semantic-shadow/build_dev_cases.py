"""Build the 30 development cases for human labelling. Offline: no model call, no label is filled in.

Needs the local, git-ignored SEC files. Writes dev-cases.json (model inputs and origin), DEV-CASES.zh-TW.md
(what the labeller reads) and DEV-LABELS.csv (blank). Never overwrites an existing DEV-LABELS.csv.
"""
import csv
import glob
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(HERE)]
import run_s3_mvp as engine  # noqa: E402
from s3_scope import filing_scope_definitions  # noqa: E402

METRIC = {"Q_REV_001": "revenue", "Q_OPI_001": "operating_income", "Q_OPM_001": "operating_margin",
          "Q_NET_001": "net_income", "Q_NPM_001": "net_margin", "Q_OCF_001": "operating_cash_flow",
          "Q_INT_001": "interest_expense", "Q_INV_001": "inventory", "Q_CA_002": "current_assets",
          "Q_OCF_003": "net_income_to_operating_cash_flow_reconciliation"}
# Passages named in the bad-case register: (accession, paragraph number, question).
HISTORICAL = [
    ("0000018230-26-000008", 342, "Q_OCF_001"), ("0001045810-25-000023", 428, "Q_REV_001"),
    ("0000732712-26-000007", 224, "Q_REV_001"), ("0000732712-26-000007", 263, "Q_NET_001"),
    ("0000089800-26-000008", 260, "Q_REV_001"), ("0001628280-26-005345", 347, "Q_NPM_001"),
    ("0000829224-25-000114", 272, "Q_REV_001"), ("0000829224-25-000114", 273, "Q_OPM_001"),
    ("0000100885-26-000037", 212, "Q_OCF_001"), ("0000320193-25-000079", 287, "Q_REV_001"),
    ("0001628280-26-005345", 349, "Q_REV_001"), ("0000077476-26-000007", 294, "Q_REV_001"),
]
# Written for this experiment; fictional companies. (question, heading, lead-in, previous, passage, segments)
AUTHORED = [
    ("Q_REV_001", "Item 7. MD&A > Executive Overview", "", "Fiscal 2025 was a year of continued investment.",
     "Coatings Group revenue rose 9% on higher contractor demand.", ["Coatings Group", "Consumer Group"]),
    ("Q_REV_001", "Item 7. MD&A > Results of Operations", "", "Total net sales were $8.4 billion.",
     "Total net sales increased 6%, led by a 14% increase in Aftermarket Services, partly offset by lower "
     "equipment deliveries.", ["Aftermarket Services", "Equipment"]),
    ("Q_OPI_001", "Item 7. MD&A > Summary", "", "Operating income was $612 million compared with $655 million.",
     "During the year we raised wages, opened two distribution centers and changed our loyalty program.", []),
    ("Q_NET_001", "Item 7. MD&A > Non-GAAP Financial Measures", "",
     "The table below reconciles reported results to adjusted results.",
     "Adjusted net income increased 11%, primarily due to lower interest expense.", []),
    ("Q_OCF_001", "Item 7. MD&A > Liquidity and Capital Resources", "",
     "Cash and equivalents were $1.1 billion at year end.",
     "We expect cash from operations to improve next year if inventory levels normalize.", []),
    ("Q_REV_001", "Item 7. MD&A > Results of Operations > Americas",
     "The changes below relate to the Americas segment.", "",
     "Revenue increased due to the following: favorable pricing of $120 million and higher volume of "
     "$45 million.", ["Americas", "Europe"]),
]
LABEL_COLUMNS = ["case_id", "判定", "支持程度", "不授權原因", "範圍", "指標", "因果", "標註人", "日期", "備註"]
TOTAL, HISTORICAL_PER_FILING = 30, 6
SAVED_FILINGS = {"0000089800-26-000008": "docs/S3-simplified-mvp/experiments/held-out-shw-vz/sources/SHW/SHW.html"}


# Filing not saved: definition copied from the text preserved in the earlier CAT experiment records.
KNOWN_DEFINITIONS = {"0000018230-26-000008": {
    "Machinery, Power & Energy (MP&E)": "Caterpillar Inc. and its subsidiaries, excluding Financial Products."}}


def normal(text):
    return " ".join((text or "").split())


def rank(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()


def similar(a, b):
    x, y = (set(re.findall(r"[a-z]+", s.lower())) for s in (a, b))
    return bool(x | y) and len(x & y) / len(x | y) >= 0.7


def skip(path):
    return "v1.1-" in path or "statement-role-probe" in path


def saved_links():
    pool = {}
    paths = glob.glob(str(ROOT / "docs/S3-simplified-mvp/experiments/**/Q_*.json"), recursive=True)
    paths += glob.glob(str(ROOT / "app/demo-data/*/Q_*.json"))
    for path in sorted(paths):
        qid = Path(path).stem
        if skip(path) or qid not in METRIC:
            continue
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        candidates = data.get("candidates") or []
        found = []
        for key in ("mini", "sol"):
            parsed = (data.get(key) or {}).get("parsed") if isinstance(data.get(key), dict) else None
            for link in ((parsed or {}).get("links") or []) + ((parsed or {}).get("claims") or []):
                i = link.get("evidence_index")
                if i and 1 <= i <= len(candidates) and link.get("source_quote") \
                        and link.get("requirement_id", "R2") == "R2":
                    found.append((candidates[i - 1], link["source_quote"]))
        for item in data.get("scope_authorization") or []:
            match = next((c for c in candidates if c.get("id") == item.get("id")), None)
            if match and item.get("quote"):
                found.append((match, item["quote"]))
        for candidate, quote in found:
            pool.setdefault((candidate["id"], normal(quote), qid),
                            {"candidate": candidate, "quote": quote, "qid": qid,
                             "record": Path(path).relative_to(ROOT).as_posix()})
    return pool


def filings():
    """Saved current-year filings, parsed once, excluding diagnostic-set and probe material."""
    documents, seen = [], set()
    for path in sorted(glob.glob(str(ROOT / "docs/S3-simplified-mvp/experiments/**/*.htm*"), recursive=True)
                       + glob.glob(str(ROOT / "app/demo-data/**/*.htm*"), recursive=True)):
        if skip(path) or "prior" in Path(path).name:
            continue
        html = Path(path).read_text(encoding="utf-8-sig", errors="replace")
        digest = hashlib.sha256(html.encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            documents.append({"html": html, "paragraphs": engine.paragraphs(html, {"accession": "X"})})
    return documents


def filing_facts(document):
    """Glossary subsets and the axis member names the filing declares."""
    if "facts" not in document:
        axes = {"StatementBusinessSegmentsAxis": "segments", "ProductOrServiceAxis": "products",
                "StatementGeographicalAxis": "geographies"}
        names = {v: set() for v in axes.values()}
        for member in BeautifulSoup(document["html"], "html.parser").find_all("xbrldi:explicitmember"):
            kind = axes.get(member.get("dimension", "").split(":")[-1])
            if kind:
                local = re.sub(r"(Segment)?Member$", "", member.get_text(strip=True).split(":")[-1])
                names[kind].add(" ".join(re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", local)))
        document["facts"] = {"definitions": filing_scope_definitions(document["html"]),
                             **{k: sorted(v) for k, v in names.items()}}
    return document["facts"]


def rebuild(entry, documents):
    """Neighbouring paragraphs from the full filing; candidate-only when the filing was not saved."""
    text = normal(entry["candidate"]["text"])
    for document in documents:
        paragraphs = document["paragraphs"]
        for i, paragraph in enumerate(paragraphs):
            if normal(paragraph["text"]) == text:
                lead = next((p["text"] for p in reversed(paragraphs[max(0, i - 4):i])
                             if p["text"].rstrip().endswith(":") or "due to the following" in p["text"].lower()), "")
                return {"previous": [p["text"] for p in paragraphs[max(0, i - 2):i]],
                        "next": paragraphs[i + 1]["text"] if i + 1 < len(paragraphs) else "",
                        "lead_in": lead, **filing_facts(document)}, True
    return {"previous": [], "next": "", "lead_in": "", "definitions": {}, "segments": [],
            "products": [], "geographies": []}, False


def historical(accession, number, qid, pool, documents):
    suffix = f"{accession}-live-p{number:04d}"
    names = (suffix, f"{accession}-p{number:04d}")  # early records have no "-live-"
    matches = sorted((v for v in pool.values() if v["candidate"]["id"] in names),
                     key=lambda v: (v["qid"] != qid, rank(v["quote"])))
    if matches:
        return {**matches[0], "qid": qid, "origin": "historical"}
    # Not nominated in any saved record: take the paragraph itself from the saved filing.
    for path in sorted(glob.glob(str(ROOT / "docs/S3-simplified-mvp/experiments/**/Q_*.json"), recursive=True)):
        if skip(path):
            continue
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for candidate in (data.get("candidates") or []) if isinstance(data, dict) else []:
            if candidate.get("id") in names:
                return {"candidate": candidate, "quote": candidate["text"], "qid": qid, "origin": "historical",
                        "record": Path(path).relative_to(ROOT).as_posix()}
    if accession in SAVED_FILINGS:  # passage never saved as a candidate: rebuild it from the filing
        path = ROOT / SAVED_FILINGS[accession]
        paragraph = engine.paragraphs(path.read_text(encoding="utf-8-sig", errors="replace"),
                                      {"accession": accession})[number - 1]
        return {"candidate": paragraph, "quote": paragraph["text"], "qid": qid, "origin": "historical",
                "record": path.relative_to(ROOT).as_posix()}
    return None


def main():
    pool, documents = saved_links(), filings()
    chosen, per_filing, per_metric, per_passage = [], Counter(), Counter(), Counter()

    def take(entry, filing_cap):
        accession = entry["candidate"]["id"][:20]
        passage = entry["candidate"]["id"]
        if (per_filing[accession] >= filing_cap or per_passage[passage] >= 2
                or any(c["qid"] == entry["qid"] and similar(c["quote"], entry["quote"]) for c in chosen)):
            return False
        chosen.append(entry)
        per_filing[accession] += 1
        per_metric[accession, entry["qid"]] += 1
        per_passage[passage] += 1
        return True

    missing = []
    for accession, number, qid in HISTORICAL:
        entry = historical(accession, number, qid, pool, documents)
        if not entry or not take(entry, HISTORICAL_PER_FILING):
            missing.append(f"{accession}-p{number:04d}")

    wanted = TOTAL - len(AUTHORED)
    queues = {}
    for key, value in sorted(pool.items(), key=lambda kv: rank(*kv[0])):
        queues.setdefault(value["qid"], []).append({**value, "origin": "saved_nomination"})
    while len(chosen) < wanted and any(queues.values()):
        for qid in sorted(queues):  # round-robin over questions for metric diversity
            while queues[qid] and len(chosen) < wanted:
                entry = queues[qid].pop(0)
                accession = entry["candidate"]["id"][:20]
                if per_metric[accession, qid] < 2 and take(entry, HISTORICAL_PER_FILING):
                    break

    cases = []
    for entry in chosen:
        context, complete = rebuild(entry, documents)
        known = KNOWN_DEFINITIONS.get(entry["candidate"]["id"][:20])
        if known:
            context = {**context, "definitions": {**context["definitions"], **known}}
        cases.append({"origin": entry["origin"], "record": entry["record"],
                      "passage_id": entry["candidate"]["id"], "context_complete": complete,
                      "input": {"target_metric": METRIC[entry["qid"]], "target_scope": "consolidated",
                                "quote": entry["quote"], "passage": entry["candidate"]["text"],
                                "heading": " > ".join(entry["candidate"].get("section_path") or []), **context}})
    for index, (qid, heading, lead, previous, passage, segments) in enumerate(AUTHORED, 1):
        cases.append({"origin": "authored", "record": None, "passage_id": f"authored-{index:02d}",
                      "context_complete": True,
                      "input": {"target_metric": METRIC[qid], "target_scope": "consolidated", "quote": passage,
                                "passage": passage, "heading": heading, "previous": [previous] if previous else [],
                                "next": "", "lead_in": lead, "definitions": {}, "segments": segments,
                                "products": [], "geographies": []}})
    cases.sort(key=lambda c: rank("order", c["passage_id"], c["input"]["target_metric"], c["input"]["quote"]))
    for index, case in enumerate(cases, 1):
        case["case_id"] = f"D{index:02d}"

    (HERE / "dev-cases.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# 開發組待標註案例", "",
             "只看本檔與[標註準則](LABEL-GUIDE.zh-TW.md)作答，填在 [DEV-LABELS.csv](DEV-LABELS.csv)。"
             "標完前請不要開 `dev-cases.json`、試跑結果或舊的查核紀錄。", ""]
    for case in cases:
        data = case["input"]
        lines += [f"## {case['case_id']}", "", f"- 目標指標：`{data['target_metric']}`（合併範圍）",
                  f"- 章節：{data['heading'] or '（無）'}"]
        for label, key in (("部門", "segments"), ("產品成員", "products"), ("地區成員", "geographies")):
            if data[key]:
                lines.append(f"- 申報宣告的{label}：{'、'.join(data[key])}")
        for term, meaning in data["definitions"].items():
            lines.append(f"- 詞彙表定義：{term} — {meaning}")
        if not case["context_complete"]:
            lines.append("- 注意：沒有保存全文，只有本段，沒有前後文。")
        if data["lead_in"]:
            lines += ["", "引言句：", "", f"> {data['lead_in']}"]
        for text in data["previous"]:
            lines += ["", "前文：", "", f"> {text}"]
        lines += ["", "**本段：**", "", f"> {data['passage']}", "", "**待判定的引文：**", "", f"> {data['quote']}"]
        if data["next"]:
            lines += ["", "後文：", "", f"> {data['next']}"]
        lines.append("")
    (HERE / "DEV-CASES.zh-TW.md").write_text("\n".join(lines), encoding="utf-8")

    labels = HERE / "DEV-LABELS.csv"
    if not labels.exists():
        with labels.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(LABEL_COLUMNS)
            writer.writerows([case["case_id"]] + [""] * (len(LABEL_COLUMNS) - 1) for case in cases)

    print("cases", len(cases), dict(Counter(c["origin"] for c in cases)))
    print("metrics", dict(Counter(c["input"]["target_metric"] for c in cases)))
    print("filings", dict(Counter(c["passage_id"][:20] for c in cases if c["origin"] != "authored")))
    print("incomplete context", [c["case_id"] for c in cases if not c["context_complete"]])
    print("historical not included", missing)


if __name__ == "__main__":
    main()
