"""Build the annotation review materials for RTX, DVN and CF. No embeddings, no rankings, no API calls.

  python prepare_fresh2.py   # writes fresh2/labels.draft.json, fresh2/headings.draft.json, fresh2/ANNOTATION-REVIEW.zh-TW.md
"""

import hashlib
import json
import sys
from pathlib import Path

import tiktoken

HERE = Path(__file__).resolve().parent
_argv, sys.argv = sys.argv, [sys.argv[0], "noop"]
import run as R  # noqa: E402
import run_fresh as F  # noqa: E402

sys.argv = _argv
OUT = HERE / "fresh2"
COMPANIES = ["RTX", "DVN", "CF"]
P = str.split
LABELS = {
    "RTX": {
        "Q_REV_001": {"Direct": P("p0266 p0267"), "Partial": P("p0273 p0274 p0358 p0360 p0370 p0382 p0383 p0386 p0396")},
        "Q_OPI_001": {"Direct": P("p0305"), "Partial": P("p0282 p0283 p0289 p0290 p0295 p0297 p0299 p0303 p0346 p0359 p0361 p0362 "
                                                         "p0371 p0372 p0384 p0385 p0387 p0398 p0405")},
        "Q_OPM_001": {"Direct": [], "Partial": []},
        "Q_NET_001": {"Direct": [], "Partial": P("p0305 p0308 p0311 p0313")},
        "Q_OCF_001": {"Direct": P("p0422"), "Partial": P("p0423")},
        "Q_INV_001": {"Direct": [], "Partial": []},
        "Q_INT_001": {"Direct": P("p0311"), "Partial": []},
    },
    "DVN": {
        "Q_REV_001": {"Direct": [], "Partial": P("p0287 p0289")},
        "Q_OPI_001": {"Direct": [], "Partial": P("p0287 p0289 p0292 p0294 p0296")},
        "Q_OPM_001": {"Direct": [], "Partial": []},
        "Q_NET_001": {"Direct": [], "Partial": P("p0287 p0289 p0292 p0294 p0296 p0299")},
        "Q_OCF_001": {"Direct": [], "Partial": P("p0281")},
        "Q_INV_001": {"Direct": [], "Partial": []},
        "Q_INT_001": {"Direct": [], "Partial": P("p0300")},
    },
    "CF": {
        "Q_REV_001": {"Direct": P("p0364 p0365 p0410 p0411 p0412"), "Partial": P("p0448 p0449 p0456 p0463 p0471 p0481")},
        "Q_OPI_001": {"Direct": [], "Partial": P("p0372 p0377 p0378 p0380 p0415 p0416 p0418 p0423 p0451 p0458 p0465 p0473 p0483")},
        "Q_OPM_001": {"Direct": [], "Partial": []},
        "Q_NET_001": {"Direct": P("p0379"), "Partial": P("p0380 p0426 p0430 p0432 p0434 p0438")},
        "Q_OCF_001": {"Direct": P("p0548"), "Partial": []},
        "Q_INV_001": {"Direct": [], "Partial": []},
        "Q_INT_001": {"Direct": P("p0430"), "Partial": []},
    },
}
NOTES = {
    "RTX/Q_REV_001": "p0266/p0267 explain the consolidated organic and divestiture change by segment contribution; no single total-sales sentence exists.",
    "RTX/Q_NET_001": "No paragraph explains the change in net income; p0317 only lists items. Components below operating profit are Partial.",
    "RTX/*": "Parser observation: 2025 Raytheon paragraphs (p0382-p0387) carry the section label '2024 Compared with 2023'; liquidity text sits under 'Acquisition accounting adjustments'. Not changed; recorded for BC-76-type follow-up.",
    "DVN/Q_REV_001": "DVN explains volume and price effects as contributions to earnings (p0287, p0289); counted as Partial for revenue.",
    "DVN/Q_OPI_001": "DVN reports no operating income line (BC-70); the earnings bridge components are Partial.",
    "DVN/Q_NET_001": "p0286 states net earnings for both years without a cause (excluded lead-in); bridge components are Partial.",
    "DVN/Q_OCF_001": "p0281 explains the 2025 level (higher volumes, lower taxes despite lower prices), not the change; Partial. p0303 has no cause.",
    "DVN/Q_INT_001": "p0300 explains debt issued in 2024 and redeemed in 2025 without stating the interest expense change; Partial.",
    "CF/Q_REV_001": "p0364/p0365 (market conditions) and p0410-p0412 (results) state the same company-level price and volume causes; all Direct.",
    "CF/Q_INV_001": "p0548 names inventories only as a working-capital line without a cause; excluded.",
    "*/Q_OPM_001": "No company states an operating margin change with a cause; segment gross margin percentages are a different metric.",
}


def main():
    OUT.mkdir(exist_ok=True)
    enc = tiktoken.get_encoding("cl100k_base")
    review = ["# 新公司第二批標註審閱（RTX、DVN、CF）", "",
              "草擬者：Claude（2026-12-14）。尚待專案開發者覆核；核准後凍結。尚未計算排名或嵌入。", ""]
    heads, cost = {}, {}
    for t in COMPANIES:
        d = F.BASE / f"live-{t}"
        docs = R.app["paragraphs"]((d / f"{t}.html").read_text(encoding="utf-8-sig"), R.read(d / "structured.json")["filing"])
        by = {x["id"].rsplit("-", 1)[-1]: x for x in docs}
        cost[t] = {"paragraphs": len(docs), "embedding_tokens": sum(len(enc.encode(x["text"])) for x in docs)}
        flagged = [x for x in docs if F.own_heading(x)]
        heads[t] = [{"id": x["id"].rsplit("-", 1)[-1], "words": len(x["text"].split()), "text": R.norm(x["text"])[:160],
                     "class": "title" if not x["text"].rstrip().endswith(".") else "title_with_period",
                     "substantive": False} for x in flagged]
        review += [f"## {t}（{len(docs)} 段）", ""]
        for q, v in LABELS[t].items():
            review.append(f"### {t} {q}（Direct {len(v['Direct'])}，Partial {len(v['Partial'])}）")
            if f"{t}/{q}" in NOTES:
                review.append(f"- 說明：{NOTES[f'{t}/{q}']}")
            for lab in ("Direct", "Partial"):
                for i in v[lab]:
                    x = by[i]
                    review.append(f"- **{lab}** {i}［{' > '.join(x['section_path'][-2:])}］{R.norm(x['text'])[:260]}")
            if not v["Direct"] and not v["Partial"]:
                review.append("- 無正例")
            review.append("")
        if f"{t}/*" in NOTES:
            review += [f"- 觀察：{NOTES[f'{t}/*']}", ""]
    review += ["## 共通說明", "", f"- {NOTES['*/Q_OPM_001']}", ""]
    labels = {"labeller": "Claude, 2026-12-14; pending developer review", "rules": "VALIDATION-PLAN-2.zh-TW.md section 4",
              "notes": NOTES, "labels": LABELS}
    for name, body in (("labels.draft.json", labels), ("headings.draft.json", heads), ("token-estimate.json", cost)):
        (OUT / name).write_text(json.dumps(body, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT / "ANNOTATION-REVIEW.zh-TW.md").write_text("\n".join(review), encoding="utf-8")
    for name in ("labels.draft.json", "headings.draft.json"):
        print(name, hashlib.sha256((OUT / name).read_bytes()).hexdigest()[:12])
    print(cost, {t: len(h) for t, h in heads.items()})


if __name__ == "__main__":
    main()
