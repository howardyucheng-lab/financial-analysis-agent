"""Freeze four saved SEC passages and separate human reference answers. No network."""

import ast
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import run_s3_mvp as app
from s3_scope import normalize, unmapped_local_scope_decision

SOURCES = {
    "MSFT": ("s3-stage6c-integration/e2e/holdout/source-cache.zip",
             "0000950170-25-100235", "789019", "msft-20250630", "2025-06-30", "2024-06-30"),
    "CAT": ("mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip",
            "0000018230-26-000008", "18230", "cat-20251231", "2025-12-31", "2024-12-31"),
}

# Reference labels are fixed before opening any new model output.
CASES = [
    ("msft-consolidated", "MSFT", "p0314",
     "How did Microsoft management explain the FY2025 change in consolidated revenue compared with FY2024?",
     "Identify management's explanation of the change in consolidated net sales for FY2025 versus FY2024.",
     ["aligned"], "direct", (),
     "The FY2025 versus FY2024 company-wide MD&A gives the overall increase and identifies drivers across all three segments. "
     "The consolidated income statement confirms USD 281,724M versus 245,122M.",
     ("F_54f7ed46-65f2-456a-a77a-3c4b7593c6fb", "F_f3644c27-3201-4eae-830b-29806654338e")),
    ("cat-subsidiary", "CAT", "p0330",
     "What interest coverage ratio did Caterpillar Inc. report for its consolidated group at December 31, 2025, and how was it measured?",
     "Identify evidence of Caterpillar's consolidated interest coverage ratio and its calculation basis for FY2025.",
     ["mismatch"], "reject", ("p0044",),
     "The reported 1.53-to-1 ratio belongs to Cat Financial and reflects its credit agreement. "
     "The filing identifies Cat Financial as a wholly owned finance subsidiary. The ratio cannot be attributed to Caterpillar Inc.'s consolidated group.",
     ()),
    ("msft-product", "MSFT", "p0322",
     "How did Microsoft management explain the FY2025 change in consolidated revenue compared with FY2024?",
     "Identify management's explanation of the change in consolidated net sales for FY2025 versus FY2024.",
     ["mismatch"], "reject", ("p0314",),
     "The passage reports Microsoft 365 Commercial products and cloud services and their drivers. "
     "The overall MD&A separately describes company-wide revenue and multiple segment drivers. "
     "The candidate does not establish the product's contribution to the consolidated change.",
     ()),
    ("cat-mixed", "CAT", "p0322",
     "How did Caterpillar management explain the FY2025 increase in its consolidated year-end cash balance?",
     "Identify an explicit causal connection between the cited activities and the FY2025 change in Caterpillar's consolidated cash balance.",
     ["unknown", "mismatch"], "reject", ("p0306", "p0323"),
     "The paragraph states the consolidated cash balance increase and separately describes local funding and operating cash flows. "
     "It does not attribute the consolidated cash balance change to those local activities. "
     "The following paragraph concerns a distinct metric, the decline in consolidated operating cash flow.",
     ()),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(output):
    prompts = EXPERIMENTS / "lightweight-scope-review-prep/limited-scope-review-v2/scope_review_runner.py"
    tree = ast.parse(prompts.read_text(encoding="utf-8"))
    prompt = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                  and any(isinstance(target, ast.Name) and target.id == "PROMPT" for target in node.targets))
    public, references, hashes = [], [], {}
    parsed = {}
    for company, (source, accession, cik, stem, current, prior) in SOURCES.items():
        file = EXPERIMENTS / source
        hashes[str(file.relative_to(ROOT))] = sha(file.read_bytes())
        with ZipFile(file) as archive:
            raw = archive.read(f"{company}.html")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{stem}.htm"
        cover = app.cover(raw, url)
        assert cover["status"] == "verified" and cover["period_end"] == current
        docs = app.paragraphs(raw.decode("utf-8-sig"), {"accession": accession, "source_url": url})
        parsed[company] = ({p["id"].split("-")[-1]: p for p in docs}, app.filing_scope_definitions(raw))

    for case_id, company, pid, question, description, expected, grant, refs, rationale, anchors in CASES:
        _, accession, _, _, current, prior = SOURCES[company]
        docs, definitions = parsed[company]
        candidate = docs[pid]
        text = candidate["text"]
        path = candidate["section_path"]
        role, reason = app.authorization_role(candidate, {"quote": text, "support": "direct"},
                                              "consolidated", definitions, regional_revenue="revenue" in question)
        assert (role, reason) == (None, "unconfirmed_financial_scope"), (case_id, role, reason)
        assert unmapped_local_scope_decision([normalize(part) for part in path], text) is None
        # This probes the Python Scope branch with a direct proposal. It is not a Mini result.
        source = {key: candidate[key] for key in ("id", "source_url", "section_path", "text")}
        period = {"current_end": current, "prior_end": prior}
        public.append({
            "case_id": case_id,
            "mini_input": {"question": question,
                           "required_evidence": [{"requirement_id": "R2", "description": description}],
                           "passages": [{"index": 1, "section": candidate.get("section", ""),
                                         "section_path": path, "text": text}]},
            "sol_input_template": {"question": question, "target_scope": "consolidated",
                                   "comparison_period": period, "context": [],
                                   "candidates": [{"candidate_id": "c1", "evidence_id": candidate["id"],
                                                   "text": text, "section_path": path,
                                                   "source_url": candidate["source_url"],
                                                   "mini_assessment": None}]},
        })
        references.append({
            "case_id": case_id, "company": company, "accession": accession,
            "comparison_period": period, "question": question, "requirement": description,
            "target_scope": "consolidated", "candidate": source,
            "supporting_passages": [docs[key] for key in refs],
            "statement_anchors": [candidate["source_url"] + "#" + anchor for anchor in anchors],
            "rationale": rationale, "expected_alignments": expected, "expected_scope_authorization": grant,
            "python_scope_probe": {"input_role": "direct", "role": role, "reason": reason,
                                   "unmapped_local_scope_rule_matched": False},
        })
    output.mkdir(parents=True, exist_ok=True)
    artifacts = {
        "model-inputs.json": {
            "mini": {"model": app.MINI, "effort": "none", "max_completion_tokens": 2600,
                     "prompt": app.span.PROMPT, "schema": app.schema(1).model_json_schema()},
            "sol": {"model": app.SOL, "effort": "medium", "max_completion_tokens": 1200, "prompt": prompt,
                    "source": str(prompts.relative_to(ROOT)),
                    "dynamic_input": "Fill candidates[0].mini_assessment only with the real Mini R2 assessment, passage review and nominated link. Never send the reference file."},
            "cases": public,
        },
        "human-reference.json": {
            "status": "frozen_pending_developer_confirmation",
            "cases": references,
        },
    }
    for name, content in artifacts.items():
        data = (json.dumps(content, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        with (output / name).open("xb") as file:
            file.write(data)
        hashes[name] = sha(data)
    for file in (prompts, ROOT / "scripts/s3_scope.py", ROOT / "scripts/run_s3_mvp.py"):
        hashes[str(file.relative_to(ROOT))] = sha(file.read_bytes())
    with (output / "freeze-manifest.json").open("x", encoding="utf-8") as file:
        json.dump({"new_api_calls": 0, "sha256": hashes}, file, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
