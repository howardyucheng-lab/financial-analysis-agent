"""B1: Python detects semantic risks (F1 mixed net income basis, F3 question metric named under another metric's lead-in)
and routes them to the existing Sol review; Sol may only restore a passage's role with its own confirming claim.
F3b (multi-metric lead-in, unlabelled passage) stays a deterministic reject. No API calls: model calls are stubbed.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_accounting_basis import SEMANTIC_REVIEW as BASIS_SEMANTIC, basis_check  # noqa: E402
from s3_metric_alignment import SEMANTIC_REVIEW, governance, metric_check  # noqa: E402

MDA = ["Item 7. MD&A", "Consolidated Results of Operations"]
P0347 = ("Operating Income – Operating income decreased $2,797 million (44.1%) to $3,548 million in 2025, Adjusted Operating "
         "Income (1) decreased $822 million (13.9%) to $5,074 million and Adjusted Operating Income on a constant currency "
         "basis decreased $916 million (15.5%) to $4,980 million due to the following:")
P0349 = ("During 2025, we realized higher net pricing, which was more than offset by increased input costs and unfavorable "
         "volume/mix.")
S03 = "Higher revenue increased operating income."
S04 = ("Net revenues increased $2,096 million (5.8%) to $38,537 million, driven by higher net pricing and incremental net "
       "revenue from the Evirth acquisition.")
MULTI = "Net revenues and operating income increased in 2025 due to the following:"
S01 = "Net income attributable to Verizon rose, while net income declined."
NCI = {"status": "nci_present", "periods": {}}


def doc(pid, text, path=MDA):
    return {"id": pid, "text": text, "section_path": path, "source_url": f"https://example.test/f.htm#{pid}"}


def gov(*texts):
    return governance([doc("lead", texts[0])] + [doc(f"p{i}", t) for i, t in enumerate(texts[1:], 1)])


# ---- detection (unit) --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("quote", [S03, S04])
def test_f3_question_metric_named_under_other_lead_in_needs_semantic_review(quote):
    role, reason, check = metric_check("partial", "Q_REV_001", "p1", quote, gov(P0347, quote))
    assert (role, reason) == (None, SEMANTIC_REVIEW)
    assert check["basis"] == "quote_names_question_metric_under_other_lead_in" and "Sol must confirm" in check["review_item"]


def test_f3_does_not_fire_when_lead_in_names_the_question_metric():
    assert metric_check("partial", "Q_OPI_001", "p1", "Currency increased operating income by $94 million.",
                        gov(P0347, "Currency increased operating income by $94 million."))[:2] == ("partial", None)


@pytest.mark.parametrize("qid", ["Q_REV_001", "Q_OPI_001"])
def test_f3b_multi_metric_lead_in_alone_is_a_deterministic_reject(qid):
    role, reason, check = metric_check("partial", qid, "p1", "Higher shipment volume and favorable net pricing.",
                                       gov(MULTI, "Higher shipment volume and favorable net pricing."))
    assert (role, reason) == (None, "ambiguous_financial_metric") and check["basis"] == "multi_metric_lead_in"


def test_multi_metric_lead_in_keeps_a_passage_that_names_the_question_metric():
    text = "Net revenues increased on higher shipment volume."
    assert metric_check("partial", "Q_REV_001", "p1", text, gov(MULTI, text))[:2] == ("partial", None)


def test_adjusted_variant_of_question_metric_does_not_make_lead_in_ambiguous():
    assert metric_check("partial", "Q_OPI_001", "p1", P0349, gov(P0347, P0349))[:2] == ("partial", None)


def test_deterministic_metric_mismatch_unchanged():
    assert metric_check("partial", "Q_REV_001", "p1", P0349, gov(P0347, P0349))[:2] == (None, "financial_metric_mismatch")


@pytest.mark.parametrize("status", ["nci_present", "unknown"])
def test_f1_parent_with_unqualified_net_income_needs_semantic_review(status):
    role, reason, check = basis_check("partial", S01, [], {"status": status, "periods": {}})
    assert (role, reason) == (None, BASIS_SEMANTIC) and "Sol must confirm" in check["review_item"]


def test_f1_resolved_deterministically_when_statement_has_no_nci():
    assert basis_check("partial", S01, [], {"status": "no_nci", "periods": {}})[:2] == ("partial", None)


@pytest.mark.parametrize("quote,expected", [
    ("Net income attributable to Verizon decreased on higher depreciation.", ("partial", None)),
    ("Net income attributable to Verizon and net income attributable to noncontrolling interests both declined.",
     (None, "unconfirmed_accounting_basis")),
    ("Consolidated net income including noncontrolling interests declined.", (None, "accounting_basis_mismatch")),
])
def test_other_basis_verdicts_unchanged(quote, expected):
    assert basis_check("partial", quote, [], NCI)[:2] == expected


def test_checks_remain_veto_only():
    assert metric_check(None, "Q_REV_001", "p1", S04, gov(P0347, S04))[:2] == (None, None)
    assert basis_check(None, S01, [], NCI)[:2] == (None, None)


# ---- routing integration through run_question (model calls stubbed) ---------------------------------------------

import run_s3_mvp as app  # noqa: E402
from s3_workflow import routing  # noqa: E402

REV = "Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets."
NET = "Identify management explanation that directly addresses net income change and preserve accounting scope."


def mini_output(index, quote, source_basis="consolidated"):
    return {"requirement_evaluations": [{"requirement_id": "R2", "status": "partial", "evidence_indices": [index],
                                         "reason": "stub"}],
            "links": [{"requirement_id": "R2", "evidence_index": index, "source_quote": quote, "role": "partial",
                       "limitation": "", "source_basis": source_basis}],
            "passages": {f"p{index}": {"relevance": "highly_relevant", "reason": "stub", "limitation": ""}}}


def sol_output(index, quote, support="partial", basis="consolidated_revenue", target="consolidated_revenue"):
    claims = [] if support is None else [{"index": index, "basis": basis, "quote": quote, "period_matches": True,
                                          "support": support, "reason": "stub"}]
    return {"target_basis": target, "status": "partial" if support in ("direct", "partial") else "unresolved",
            "claims": claims, "reason": "stub"}


@pytest.fixture
def harness(monkeypatch):
    """Run the real run_question orchestration with retrieval/registry stages stubbed and model calls recorded."""
    calls = []

    def build(qid, description, docs, mini, sol, statement=NCI, sol_error=None):
        def invoke(model, effort, budget, output, prompt, payload, record):
            calls.append(model)
            if model == app.SOL:
                if sol_error:
                    raise sol_error
                return sol
            return mini

        def retrieval(ctx):
            ctx.candidates = docs

        def setup(ctx):
            ctx.descriptions = description
            ctx.inputs = {"passages": [{"index": i, "text": d["text"]} for i, d in enumerate(docs, 1)]}
            ctx.status, ctx.reason, ctx.links = "unresolved", description, []
            ctx.target_scope, ctx.scope_definitions, ctx.causes = "consolidated", {}, {}

        for name, fn in {"invoke": invoke, "question_r1": lambda ctx: None, "question_retrieval": retrieval,
                         "question_review_setup": setup, "question_registry": lambda ctx: None,
                         "question_reconciliation": lambda ctx: None, "question_registry_finalize": lambda ctx: None,
                         "question_final": lambda ctx: None, "schema": lambda n: None}.items():
            monkeypatch.setattr(app, name, fn)
        rec = {}
        company = {"income_statement_basis": statement}
        args = SimpleNamespace(fiscal_metadata={"prior": {"status": "unverified"}, "target": {"status": "unverified"}})
        captured = {}
        original = app.question_authorization

        def authorization(ctx):
            original(ctx)
            captured["ctx"] = ctx
        monkeypatch.setattr(app, "question_authorization", authorization)
        app.run_question(qid, {"question": "stub"}, company, docs, None, None, args, rec)
        return rec, captured.get("ctx")
    return build, calls


def rev_docs(passage):
    return [doc("lead", P0347), doc("p1", passage)]


def test_trigger_routes_to_sol_and_confirmed_claim_is_authorized(harness):
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, rev_docs(S04), mini_output(2, S04), sol_output(2, S04))
    assert rec["semantic_risk"] == [{"id": "p1", "trigger": "F3_metric"}]
    assert calls == [app.MINI, app.SOL]
    entry, = rec["scope_authorization"]
    assert entry["role"] == "partial" and entry["financial_metric_check"]["result"] == "sol_confirmed"
    assert entry["financial_metric_check"]["semantic_review"]["confirmed"] is True
    assert "p1" in ctx.causes


@pytest.mark.parametrize("sol", [
    sol_output(2, S03, support="none"),                                     # Sol judges it unsupported
    sol_output(2, S03, support=None),                                       # Sol does not list it
    sol_output(2, S03, basis="consolidated_operating_income"),              # Sol's basis differs from its target
    sol_output(2, S03, basis="unknown", target="unknown"),                  # basis unverifiable
])
def test_trigger_without_sol_confirmation_is_rejected(harness, sol):
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, rev_docs(S03), mini_output(2, S03), sol)
    assert calls == [app.MINI, app.SOL]
    assert not (ctx.causes if ctx else {})
    assert all(e["role"] is None for e in rec.get("scope_authorization", []))
    assert rec["scope_authorization"] == [] or rec["scope_authorization"][0]["reason"] == "semantic_review_unconfirmed"


def test_sol_failure_rejects_conservatively(harness):
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, rev_docs(S04), mini_output(2, S04), None, sol_error=ValueError("bad json"))
    assert calls == [app.MINI, app.SOL]
    assert ctx is None and "evaluation_error" in rec and "scope_authorization" not in rec


def test_existing_sol_route_is_reused_not_duplicated(harness):
    build, calls = harness
    rec, _ = build("Q_REV_001", REV, rev_docs(S04), mini_output(2, S04, source_basis="unknown"), sol_output(2, S04))
    assert rec["routing"]["T3"] and rec["semantic_risk"]
    assert calls.count(app.SOL) == 1


def test_no_trigger_no_extra_sol_call(harness):
    build, calls = harness
    text = "Net revenues increased in 2025, driven by higher net pricing."
    rec, ctx = build("Q_REV_001", REV, [doc("p0", text)], mini_output(1, text), None)
    assert "semantic_risk" not in rec and calls == [app.MINI]
    assert rec["scope_authorization"][0]["role"] == "partial"


def test_sol_cannot_override_deterministic_metric_veto(harness):
    build, calls = harness
    # Mini proposes S04 (trigger) and Sol also claims the unlabelled p0349 under the operating income lead-in.
    docs = [doc("lead", P0347), doc("p1", S04), doc("p2", P0349)]
    sol = sol_output(2, S04)
    sol["claims"].append({"index": 3, "basis": "consolidated_revenue", "quote": P0349, "period_matches": True,
                          "support": "direct", "reason": "stub"})
    rec, ctx = build("Q_REV_001", REV, docs, mini_output(2, S04), sol)
    got = {e["id"]: (e["role"], e["reason"]) for e in rec["scope_authorization"]}
    assert got["p2"] == (None, "financial_metric_mismatch") and got["p1"][0] == "partial"


def test_sol_cannot_override_deterministic_basis_veto(harness):
    build, calls = harness
    incl = "Consolidated net income including noncontrolling interests declined on higher interest expense."
    docs = [doc("p1", S01, ["Item 7. MD&A", "Consolidated Results of Operations"]),
            doc("p2", incl, ["Item 7. MD&A", "Consolidated Results of Operations"])]
    sol = sol_output(1, S01, support="direct", basis="consolidated_net_income_attributable_to_parent",
                     target="consolidated_net_income_attributable_to_parent")
    sol["claims"].append({"index": 2, "basis": "consolidated_net_income_attributable_to_parent", "quote": incl,
                          "period_matches": True, "support": "direct", "reason": "stub"})
    rec, ctx = build("Q_NET_001", NET, docs, mini_output(1, S01), sol)
    assert rec["semantic_risk"] == [{"id": "p1", "trigger": "F1_basis"}]
    got = {e["id"]: (e["role"], e["reason"]) for e in rec["scope_authorization"]}
    assert got["p2"] == (None, "accounting_basis_mismatch")
    assert got["p1"][0] == "direct"
    assert next(e for e in rec["scope_authorization"] if e["id"] == "p1")["accounting_basis_check"]["result"] == "sol_confirmed"


def test_f1_without_sol_confirmation_is_rejected(harness):
    build, calls = harness
    docs = [doc("p1", S01)]
    rec, ctx = build("Q_NET_001", NET, docs, mini_output(1, S01),
                     sol_output(1, S01, support="partial", basis="consolidated_net_income",
                                target="consolidated_net_income_attributable_to_parent"))
    entry, = rec["scope_authorization"]
    assert (entry["role"], entry["reason"]) == (None, "semantic_review_unconfirmed")
    assert entry["accounting_basis_check"]["semantic_review"]["confirmed"] is False


def test_graph_router_sends_semantic_risk_to_sol():
    ctx = SimpleNamespace(failed_evaluation=False, rec={"routing": {"T1": False, "T2": False, "T3": False},
                                                         "semantic_risk": [{"id": "p1", "trigger": "F3_metric"}]})
    assert routing.after_mini({"execution": ctx}) == "sol"
    ctx.rec["semantic_risk"] = []
    assert routing.after_mini({"execution": ctx}) == "authorization"
    ctx.failed_evaluation = True
    ctx.rec["semantic_risk"] = [{"id": "p1"}]
    assert routing.after_mini({"execution": ctx}) == "r2_registry"
