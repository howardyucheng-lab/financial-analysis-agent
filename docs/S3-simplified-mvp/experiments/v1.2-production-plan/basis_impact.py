"""Can the Layer 1 fallback change which explanations are authorized?  python basis_impact.py
The only link is the income-statement basis status read by basis_check (net income questions). Saved records of the affected companies
contain no such check, so every combination of wording and status is tried on the engine's own function. Offline."""
import itertools, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / "scripts"))
from s3_accounting_basis import basis_check
load = lambda n: json.loads((HERE.parent / "v1.2-statement-reader" / n).read_text(encoding="utf-8")); A, B = load("engine-baseline.json"), load("replay.json")
WORDS = {"parent": "Net income attributable to common stockholders increased.", "including_nci": "Consolidated net income increased.",
         "nci": "Net income attributable to noncontrolling interests increased.", "unqualified": "Net income increased."}
combos = [" ".join(WORDS[k] for k in c) for n in range(1, 5) for c in itertools.combinations(WORDS, n)]
verdict = lambda text, heading, status: basis_check("partial", text, [heading] if heading else [], {"status": status})[:2]
out = {"filings_using_fallback": {c: [A[c]["basis"], B[c]["basis"]] for c in sorted(B) if B[c].get("fallback_used")}, "transitions": {}}
for old, new in itertools.permutations(("unknown", "nci_present", "no_nci"), 2):
    changes = [(verdict(t, h, old), verdict(t, h, new), t, h) for t in combos for h in ["", *WORDS.values()]]
    group = lambda v: "authorized" if v[0] else "Sol review" if v[1] == "semantic_review_required" else "rejected"
    out["transitions"][f"{old} -> {new}"] = {"cases": len(changes), "outcome_changed": sum(group(a) != group(b) for a, b, *_ in changes),
        "to": sorted({f"{group(a)} -> {group(b)}" for a, b, *_ in changes if group(a) != group(b)}), "examples": [t for a, b, t, h in changes if group(a) != group(b)][:2]}
(HERE / "basis-impact.json").write_text(json.dumps(out, indent=1), encoding="utf-8"); print(json.dumps(out, indent=1))
