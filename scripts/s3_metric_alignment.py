"""BC-62: veto evidence governed by a causal lead-in that names a different financial metric.

A lead-in such as "Operating income decreased ... due to the following:" governs the next passages of its section
(BC-58 stop rules). Those passages explain the metric the lead-in names, whatever route brought them into the
candidates (Top 15 or context expansion). Python only compares words in the filing with the question's fixed metric:
- the governed passage's own quote names the question metric, or the lead-in names it: unchanged;
- the lead-in names other metrics only: financial_metric_mismatch;
- the lead-in names no metric in the closed lexicon: unconfirmed_financial_metric.
Passages no lead-in governs are not checked. The check may only veto: it never raises support or re-authorizes.
"""
import re

from s3_context_expansion import following, is_trigger

# B1: a semantic risk Python can detect but not resolve; only Sol's own claim on the passage may restore its role.
SEMANTIC_REVIEW = "semantic_review_required"

QUESTION_METRIC = {"Q_REV_001": "revenue", "Q_OPI_001": "operating_income", "Q_OPM_001": "operating_margin",
                   "Q_NET_001": "net_income", "Q_NPM_001": "net_margin", "Q_OCF_001": "operating_cash_flow"}
# Closed lexicon, most specific first; each match is removed before the next pattern runs, so
# "adjusted operating income" is not also read as operating income, nor "operating margin" as operating income.
METRICS = [
    ("adjusted_operating_income", r"adjusted operating (?:income|profit)"),
    ("operating_margin", r"operating (?:income |profit )?margin"),
    ("gross_margin", r"gross (?:profit )?margin"),
    ("net_margin", r"net (?:income |profit )?margin"),
    ("operating_income", r"operating (?:income|profit)|income from operations"),
    ("gross_profit", r"gross profit"),
    ("net_income", r"net (?:income|earnings|loss)"),
    ("operating_cash_flow", r"cash (?:provided by|from|generated (?:by|from)) operat\w+ activities|operating cash flows?"),
    ("revenue", r"(?:net |operating |total )?revenues?|net sales"),
    ("sga", r"selling, general and administrative expenses?"),
    ("effective_tax_rate", r"effective (?:income )?tax rate"),
    ("interest_expense", r"interest expense"),
]
_COMPILED = [(name, re.compile(rf"\b(?:{pattern})\b", re.I)) for name, pattern in METRICS]


def metrics_named(text):
    found, rest = [], text or ""
    for name, rx in _COMPILED:
        if rx.search(rest):
            found.append(name)
            rest = rx.sub(" ", rest)
    return found


def lead_sentence(text):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())[-1]


def governance(docs):
    """Map each governed passage id to its lead-in: {id: {trigger_id, lead_metrics, lead_sentence}}."""
    out = {}
    for i, doc in enumerate(docs):
        if not is_trigger(doc):
            continue
        sentence = lead_sentence(doc["text"])
        for passage, stop in following(docs, i):
            if stop:
                break
            out.setdefault(passage["id"], {"trigger_id": doc["id"], "lead_metrics": metrics_named(sentence),
                                           "lead_sentence": sentence[:400]})
    return out


def metric_check(role, qid, passage_id, quote, governed):
    """Return (role, reason, check). Only a governed passage is checked; the check may only set role to None."""
    target = QUESTION_METRIC.get(qid)
    lead = governed.get(passage_id)
    if target is None or lead is None:
        return role, None, None
    own = metrics_named(quote)
    # Adjusted variants of the question metric belong to the same family; any other lead-in metric is a different one.
    others = set(lead["lead_metrics"]) - {target, "adjusted_" + target}
    if target in own and lead["lead_metrics"] and target not in lead["lead_metrics"]:
        # F3: the quote names the question metric but the lead-in explains another; the quote may only cite it as a cause.
        verdict, basis = SEMANTIC_REVIEW, "quote_names_question_metric_under_other_lead_in"
    elif target in own:
        verdict, basis = None, "quote_names_question_metric"
    elif not lead["lead_metrics"]:
        verdict, basis = "unconfirmed_financial_metric", "lead_in_names_no_metric"
    elif target in lead["lead_metrics"] and others:
        # F3b: a lead-in naming several metrics cannot by itself attribute an unlabelled passage to the question metric.
        verdict, basis = "ambiguous_financial_metric", "multi_metric_lead_in"
    elif target in lead["lead_metrics"]:
        verdict, basis = None, "lead_in_names_question_metric"
    else:
        verdict, basis = "financial_metric_mismatch", "lead_in_names_other_metric"
    check = {"question_metric": target, "lead_in_id": lead["trigger_id"], "lead_in_metrics": lead["lead_metrics"],
             "quote_metrics": own, "multi_metric": len(lead["lead_metrics"]) > 1, "basis": basis,
             "result": verdict or "aligned",
             "review_item": None if verdict is None else (
                 f"The passage names {target} but follows the lead-in {lead['trigger_id']} ('{lead['lead_sentence'][:200]}'), "
                 f"which explains {', '.join(lead['lead_metrics'])}; {target} may appear only as a cause. Sol must confirm "
                 "that the passage explains the question's metric; otherwise it is not used."
                 if verdict == SEMANTIC_REVIEW else
                 f"This passage follows the lead-in {lead['trigger_id']} ('{lead['lead_sentence'][:200]}'), which explains "
                 f"{', '.join(lead['lead_metrics']) or 'no identifiable financial metric'}; the question asks about {target}. "
                 "Confirm in the filing whether the passage explains the question's metric before using it.")}
    if role is None or verdict is None:
        return role, None, check
    return None, verdict, check
