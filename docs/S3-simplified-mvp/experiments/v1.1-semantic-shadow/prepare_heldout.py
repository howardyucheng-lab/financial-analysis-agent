"""Held-out candidates: the engine's own retrieval and Mini nomination, then a blank annotation set.

No judge model is run here. Paid calls (embeddings and Mini nomination) go through the same budget gate and
ledger as the development round.

  python prepare_heldout.py --dry-run     paragraph counts, no call
  python prepare_heldout.py --nominate    paid; finished questions are not repeated
  python prepare_heldout.py --build       offline; writes the cases and a blank label sheet

heldout-nominations.json holds Mini's own ratings. The labeller must not open it.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import httpx
from dotenv import load_dotenv

import build_dev_cases as build
import run_shadow as shadow
from heldout_authored import AUTHORED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
engine = build.engine
NOMINATIONS = HERE / "heldout-nominations.json"
ROTATION = ["Q_OPI_001", "Q_NET_001", "Q_OCF_001"]
PER_QUESTION, PER_FILING = 2, 6


def companies():
    return json.loads((HERE / "heldout-companies.json").read_text(encoding="utf-8"))["companies"]


def questions_for(index):
    """Revenue for every company, plus two of three other metrics in turn."""
    return ["Q_REV_001", ROTATION[index % 3], ROTATION[(index + 1) % 3]]


def filing_of(company):
    return {"ticker": company["ticker"], "accession": company["accession"],
            "filing_date": company["filing_date"], "source_url": company["source_url"]}


def read_html(company):
    return (HERE / "live-heldout" / company["ticker"] / f"{company['ticker']}.html").read_text(
        encoding="utf-8-sig", errors="replace")


def fiscal_metadata(company, html):
    current = engine.cover(html.encode("utf-8"), company["source_url"])
    # The prior filing is not downloaded: its year follows the current cover, its end date is SEC metadata.
    prior = {"fiscal_year": current["fiscal_year"] - 1, "period_end": company["prior_period_end"],
             "status": "verified"}
    return {"target": current, "prior": prior}


def nominate():
    load_dotenv(ROOT / ".env")
    data = json.loads(NOMINATIONS.read_text(encoding="utf-8")) if NOMINATIONS.exists() else {"runs": []}
    done = {(r["ticker"], r["qid"]) for r in data["runs"] if "links" in r}
    bank = json.loads(engine.QUESTION_BANK.read_text(encoding="utf-8"))["questions"]
    ledger = shadow.budget.Ledger(HERE / "budget-ledger.sqlite", limit=shadow.LIMIT)

    class MeteredClient(httpx.Client):
        def send(self, request, **kwargs):
            return shadow.budget.gated_send(httpx.Client.send, ledger, "heldout-nomination", self, request, **kwargs)

    sdk, chat = engine.OpenAI, engine.ChatOpenAI
    with MeteredClient(timeout=90, follow_redirects=False) as transport:
        engine.OpenAI = lambda **kw: sdk(http_client=transport, **kw)
        engine.ChatOpenAI = lambda **kw: chat(http_client=transport, **kw)
        client = engine.OpenAI(timeout=60, max_retries=0)
        for index, company in enumerate(companies()):
            wanted = [q for q in questions_for(index) if (company["ticker"], q) not in done]
            if not wanted:
                continue
            html = read_html(company)
            docs = engine.paragraphs(html, filing_of(company))
            args = SimpleNamespace(fiscal_metadata=fiscal_metadata(company, html),
                                   current=company["period_end"], prior=company["prior_period_end"])
            embedding = {}
            vectors = engine.embed(client, [d["text"] for d in docs], embedding)
            for qid in wanted:
                rec = {}
                ctx = engine.question_context(qid, bank[qid], {}, docs, vectors, client, args, rec)
                reqs = bank[qid].get("required_evidence") or [
                    {"requirement_id": "R2", "description": bank[qid]["question"]}]
                ctx.r2, = [r for r in reqs if r["requirement_id"] == "R2"]
                ctx.rows, ctx.r1_status = [], "Unresolved"
                run = {"ticker": company["ticker"], "qid": qid, "embedding_tokens": embedding.get("tokens")}
                try:
                    engine.question_retrieval(ctx)
                    engine.question_review_setup(ctx)
                    engine.question_mini(ctx)
                    raw = rec["mini"]["parsed"]["links"]
                    run["links"] = [{"candidate": ctx.candidates[l["evidence_index"] - 1], "quote": l["source_quote"]}
                                    for l in raw if l["requirement_id"] == "R2"
                                    and 1 <= l["evidence_index"] <= len(ctx.candidates)]
                    run["record"] = rec
                except shadow.budget.BudgetStop as stop:
                    raise SystemExit(f"Budget gate stopped the run: {stop}") from None
                except Exception as error:
                    run["error"] = f"{type(error).__name__}: {error}"[:300]
                data["runs"] = [r for r in data["runs"] if (r["ticker"], r["qid"]) != (company["ticker"], qid)]
                data["runs"].append(run)
                NOMINATIONS.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
                print(company["ticker"], qid, len(run.get("links", [])), run.get("error", ""), flush=True)


def select(runs):
    """At most two quotes per company and metric, hash order, no near-duplicates; blind to Mini's ratings."""
    chosen, per_passage, per_filing = [], Counter(), Counter()
    for run in sorted(runs, key=lambda r: (r["ticker"], r["qid"])):
        taken = 0
        for link in sorted(run.get("links", []), key=lambda x: build.rank(x["candidate"]["id"], x["quote"])):
            passage = link["candidate"]["id"]
            # The engine's citation check rejects a stitched or altered quote before any judge would see it.
            if build.normal(link["quote"]) not in build.normal(link["candidate"]["text"]):
                continue
            same = any(c["qid"] == run["qid"] and c["ticker"] == run["ticker"]
                       and (build.similar(c["quote"], link["quote"]) or c["candidate"]["id"] == passage)
                       for c in chosen)
            if taken < PER_QUESTION and not same and per_passage[passage] < 2 and per_filing[run["ticker"]] < PER_FILING:
                chosen.append({"ticker": run["ticker"], "qid": run["qid"], **link})
                taken += 1
                per_passage[passage] += 1
                per_filing[run["ticker"]] += 1
    return chosen


def build_cases():
    runs = json.loads(NOMINATIONS.read_text(encoding="utf-8"))["runs"]
    documents = {}
    for company in companies():
        html = read_html(company)
        documents[company["ticker"]] = {"html": html, "paragraphs": engine.paragraphs(html, filing_of(company))}
    cases = []
    for entry in select(runs):
        context, complete = build.rebuild(entry, [documents[entry["ticker"]]])
        cases.append({"origin": "heldout_nomination", "ticker": entry["ticker"],
                      "passage_id": entry["candidate"]["id"], "context_complete": complete,
                      "input": {"target_metric": build.METRIC[entry["qid"]], "target_scope": "consolidated",
                                "quote": entry["quote"], "passage": entry["candidate"]["text"],
                                "heading": " > ".join(entry["candidate"].get("section_path") or []), **context}})
    for number, item in enumerate(AUTHORED, 1):
        qid, heading, lead, previous, passage, segments, definitions = item
        cases.append({"origin": "authored", "ticker": None, "passage_id": f"heldout-authored-{number:02d}",
                      "context_complete": True,
                      "input": {"target_metric": build.METRIC[qid], "target_scope": "consolidated", "quote": passage,
                                "passage": passage, "heading": heading, "previous": [previous] if previous else [],
                                "next": "", "lead_in": lead, "definitions": definitions, "segments": segments,
                                "products": [], "geographies": []}})
    cases.sort(key=lambda c: build.rank("heldout", c["passage_id"], c["input"]["target_metric"], c["input"]["quote"]))
    for index, case in enumerate(cases, 1):
        case["case_id"] = f"H{index:02d}"

    labels = HERE / "HELDOUT-LABELS.csv"
    if labels.exists():
        raise SystemExit("HELDOUT-LABELS.csv exists; the held-out set is not rebuilt over it.")
    (HERE / "heldout-cases.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")
    write_reading_copy(cases)
    with labels.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(build.LABEL_COLUMNS)
        writer.writerows([c["case_id"]] + [""] * (len(build.LABEL_COLUMNS) - 1) for c in cases)
    natural = [c for c in cases if c["origin"] == "heldout_nomination"]
    print("cases", len(cases), "natural", len(natural), "authored", len(cases) - len(natural))
    print("companies", dict(Counter(c["ticker"] for c in natural)))
    print("metrics", dict(Counter(c["input"]["target_metric"] for c in cases)))
    print("incomplete context", [c["case_id"] for c in cases if not c["context_complete"]])


def write_reading_copy(cases):
    lines = ["# 保留組待標註案例", "",
             "只看本檔與[標註準則](LABEL-GUIDE.zh-TW.md)作答，填在 [HELDOUT-LABELS.csv](HELDOUT-LABELS.csv)。",
             "請**獨立判斷**：不要用 AI 起草或代為判定，不要開 `heldout-cases.json`、`heldout-nominations.json` "
             "或任何模型結果。標完並 commit 之前，不會執行判定模型。", ""]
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
            lines.append("- 注意：沒有重建出前後文。")
        if data["lead_in"]:
            lines += ["", "引言句：", "", f"> {data['lead_in']}"]
        for text in data["previous"]:
            lines += ["", "前文：", "", f"> {text}"]
        lines += ["", "**本段：**", "", f"> {data['passage']}", "", "**待判定的引文：**", "", f"> {data['quote']}"]
        if data["next"]:
            lines += ["", "後文：", "", f"> {data['next']}"]
        lines.append("")
    (HERE / "HELDOUT-CASES.zh-TW.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--nominate", action="store_true")
    mode.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.dry_run:
        for index, company in enumerate(companies()):
            html = read_html(company)
            docs = engine.paragraphs(html, filing_of(company))
            meta = fiscal_metadata(company, html)
            print(company["ticker"], len(docs), "paragraphs, about", sum(len(d["text"]) for d in docs) // 4,
                  "tokens, FY", meta["target"]["fiscal_year"], questions_for(index))
    elif args.nominate:
        nominate()
    else:
        build_cases()


if __name__ == "__main__":
    main()
