"""Test a narrow table scope handoff without changing the official gate."""

import copy
import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
EX = HERE.parent
PREVIOUS = EX / "analytical-table-scope-proof"
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app
from s3_scope import normalize, unmapped_local_scope_decision


def read(path):
    return json.loads(path.read_bytes())


def fresh_proof():
    spec = importlib.util.spec_from_file_location("analytical_scope_proof", PREVIOUS / "proof.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with TemporaryDirectory() as tmp, patch.object(module, "HERE", Path(tmp)):
        module.main()
        result = read(Path(tmp) / "scope-proof.json")
    assert result == read(PREVIOUS / "scope-proof.json")
    return result


def evaluate(source, citation, assertion, proof, definitions, fiscal):
    """Scope proof applies only to a matched table citation and never establishes a cause."""
    link = {"index": 1, "quote": citation["quote"], "support": "direct"}
    _, objective = app.router.objective("supported", [link], [source])
    if not objective:
        return "invalid_citation", None
    if app.prior_only_disclosure(citation["quote"], fiscal):
        return "prior_period_only", None
    role, reason = app.authorization_role(source, link, "consolidated", definitions, regional_revenue=True)
    conflict = unmapped_local_scope_decision([normalize(x) for x in source["section_path"]], citation["quote"])
    if reason == "different_financial_scope" or conflict is not None:
        return "existing_scope_conflict", None
    if proof is None or proof["status"] != "verified_scope_only":
        return "validated_scope_proof_missing", None
    table = proof["table"]
    expected = {
        "accession": proof["filing"]["accession"], "table_id": table["id"], "table_number": table["number"],
        "row": table["row"], "source_url": table["source_url"], "table_sha256": table["table_sha256"],
        "periods": {k: v["period_end"] for k, v in proof["periods"].items()}, "quote": table["literal_row"],
    }
    if any(citation[key] != value for key, value in expected.items()):
        return "scope_proof_citation_binding_mismatch", None
    if (source["id"], source["accession"], source["source_url"], source["source_html_sha256"], source["section_path"]) != (
            table["id"], expected["accession"], table["source_url"], table["table_sha256"], table["section_path"]):
        return "scope_proof_source_binding_mismatch", None
    if expected["periods"] != {k: v["period_end"] for k, v in fiscal.items()}:
        return "scope_proof_question_period_mismatch", None
    columns = {cell["column_offset_1_based"]: cell for cell in table["cells"]}
    cell = columns.get(citation["column"])
    if cell is None or citation["column_header"] != cell["header"]:
        return "scope_proof_column_binding_mismatch", None
    if assertion["kind"] == "reported_change" and assertion["basis"] == "GAAP":
        if cell["header"] != "Reported % Change, GAAP measure":
            return "accounting_basis_mismatch", "consolidated"
        if Decimal(str(assertion["value"])) != Decimal(cell["literal_value"]) or assertion["unit"] != "%":
            return "reported_value_or_unit_mismatch", "consolidated"
        return "verified_scope_and_reported_value_only", "consolidated"
    if assertion["basis"] == "GAAP" and "organic" in cell["header"].casefold():
        return "accounting_basis_mismatch", "consolidated"
    return "claim_entailment_unverified", "consolidated"


def main():
    evidence = fresh_proof()
    proof = evidence["positive"]
    poc = read(EX / "analytical-table-bypass-poc/result.json")
    pep_case = poc["cases"]["PEP/Q_REV_001"]
    source, = pep_case["additional_candidates"]
    frozen = EX / "pep-one-click-candidate-acceptance/live-01"
    company = read(frozen / "structured.json")
    fiscal = read(frozen / "fiscal-metadata.json")
    table = proof["table"]
    gaap, = [c for c in table["cells"] if c["header"] == "Reported % Change, GAAP measure"]
    organic, = [c for c in table["cells"] if c["header"].startswith("Organic volume")]
    cite = {"accession": proof["filing"]["accession"], "table_id": table["id"], "table_number": table["number"],
            "row": table["row"], "source_url": table["source_url"], "table_sha256": table["table_sha256"],
            "periods": {k: v["period_end"] for k, v in fiscal.items()}, "quote": table["literal_row"],
            "column": gaap["column_offset_1_based"], "column_header": gaap["header"]}
    claim = {"kind": "reported_change", "value": 2, "unit": "%", "basis": "GAAP"}
    definitions = company["financial_scope_definitions"]
    cases = {}

    def check(name, expected, *, citation=cite, assertion=claim, scope_proof=proof, candidate=source, period=fiscal):
        verdict, scope = evaluate(candidate, citation, assertion, scope_proof, definitions, period)
        assert verdict == expected, (name, verdict)
        cases[name] = {"expected": expected, "actual": verdict, "scope_confirmed": scope,
                       "citation": citation, "claim": assertion, "scope_proof_present": scope_proof is not None}

    check("bound_total_gaap_observation", "verified_scope_and_reported_value_only")
    check("total_without_proof", "validated_scope_proof_missing", scope_proof=None)
    check("different_accession", "scope_proof_citation_binding_mismatch", citation={**cite, "accession": "foreign"})
    check("different_table", "scope_proof_citation_binding_mismatch", citation={**cite, "table_number": table["number"] - 1})
    check("different_year", "scope_proof_citation_binding_mismatch",
          citation={**cite, "periods": {**cite["periods"], "prior": "2023-12-30"}})
    wrong_period = copy.deepcopy(fiscal)
    wrong_period["prior"]["period_end"] = "2023-12-30"
    check("different_question_period", "scope_proof_question_period_mismatch", period=wrong_period)
    check("changed_source_digest", "scope_proof_source_binding_mismatch",
          candidate={**source, "source_html_sha256": "modified"})
    check("serialized_retrieval_text", "invalid_citation", citation={**cite, "quote": source["retrieval_text"]})
    check("wrong_header_for_bound_column", "scope_proof_column_binding_mismatch",
          citation={**cite, "column_header": organic["header"]})
    check("organic_volume_as_gaap_contribution", "accounting_basis_mismatch",
          citation={**cite, "column": organic["column_offset_1_based"], "column_header": organic["header"]},
          assertion={**claim, "kind": "driver", "value": -2})
    check("causation_unverified_even_with_scope", "claim_entailment_unverified", assertion={**claim, "kind": "causal"})
    check("incorrect_gaap_value", "reported_value_or_unit_mismatch", assertion={**claim, "value": 3})
    for control in evidence["negative_controls"]:
        if control["control"] == "same_table_segment":
            check("other_row_" + control["label"], "scope_proof_citation_binding_mismatch",
                  citation={**cite, "row": control["row"]})

    objective = app.authorization_role(source, {"quote": cite["quote"], "support": "direct"},
                                       "consolidated", definitions, regional_revenue=True)
    assert objective == (None, "unconfirmed_financial_scope")
    assert all(r["dense_top15_ids"] == r["complete_candidate_ids"][:15] for r in poc["cases"].values())
    assert pep_case["replay_before"]["financial_metrics"] == pep_case["replay_after"]["financial_metrics"]
    assert pep_case["replay_before"]["structured_rows"] == pep_case["replay_after"]["structured_rows"]
    assert not pep_case["replay_after"]["final_gate_open"]
    result = {"source_proof_verified_from_original": True, "candidate_runtime_sha256": evidence["candidate_runtime_sha256"],
              "cases": cases, "official_gate": {"role": objective[0], "reason": objective[1]},
              "controls": {"historical_poc_dense_retention": [75, 75], "pep_r1_preserved": True,
                           "official_final_gate_open": False},
              "api_calls": 0, "scope_handoff": "isolated_prototype_only"}
    with (HERE / "result.json").open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({"checks": len(cases), "positive": cases["bound_total_gaap_observation"]["actual"],
                      "official_gate": objective[1]}))


if __name__ == "__main__":
    main()
