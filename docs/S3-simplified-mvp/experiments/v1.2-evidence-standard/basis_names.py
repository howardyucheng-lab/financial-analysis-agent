"""Experiment only: compare what a passage is about with what the QUESTION asks, without relying on identical strings and without trusting the
model's own `target_basis`. The target comes from the question id. Three answers:
  same     the asked measure, whole company, right accounting basis
  other    a name we can read that is not the asked measure: another measure, one segment, another accounting basis
  unknown  a name we cannot read. Never treated as "same".
Only the model's short label is read here, never the text of the filing. An extra word that is not on the list makes the answer "other" or "unknown"."""
import re
NEUTRAL = {"consolidated", "total", "company", "companywide", "reported", "gaap", "overall", "group", "s"}  # words that change neither the measure nor the scope
MEASURES = {"revenue": ("net operating revenue", "operating revenue", "net revenue", "net sale", "revenue", "sale"),
    "operating_margin": ("operating income margin", "operating profit margin", "operating margin"), "operating_income": ("income from operation", "operating income", "operating profit", "operating earning"),
    "net_margin": ("net income margin", "net profit margin", "net margin"), "net_income": ("net income", "net earning", "net profit"),
    "interest_expense": ("interest expense",), "operating_cash_flow": ("net cash provided by operating activity", "cash provided by operating activity", "cash flow from operation", "cash from operating activity", "operating cash flow"),
    "inventory": ("ending inventory", "inventory"), "receivables": ("account receivable", "trade receivable", "receivable"),
    "gross_margin": ("gross margin", "gross profit"), "sga": ("selling general and administrative expense", "sga expense", "sg a expense"), "other_operating": ("other operating net",), "operating_loss": ("operating loss",)}
ASKED = {"Q_REV_001": "revenue", "Q_OPI_001": "operating_income", "Q_OPM_001": "operating_margin", "Q_NPM_001": "net_margin", "Q_NET_001": "net_income", "Q_INT_001": "interest_expense", "Q_OCF_001": "operating_cash_flow", "Q_INV_001": "inventory", "Q_AR_001": "receivables"}
MINORITY = re.compile(r"\b(attributable to|applicable to) (the )?(redeemable )?(noncontrolling|non controlling|minority) interest.*$")
PARENT = re.compile(r"\b(attributable to|available to|applicable to) .*$")  # after MINORITY: whatever is left is the company or its shareholders
INCLUSIVE = re.compile(r"\b(before|including|inclusive of|and) (the )?(noncontrolling|non controlling|minority) interest.*$")
PHRASES = sorted(((p, m) for m, ps in MEASURES.items() for p in ps), key=lambda x: -len(x[0]))


def words(label):
    w = [x for x in re.split(r"[^a-z0-9]+", label.lower()) if x]
    return " ".join(x[:-3] + "y" if x.endswith("ies") else x[:-1] if x.endswith("s") and len(x) > 3 and not x.endswith("ss") and x not in ("less",) else x for x in w)


def compare(question, label):
    """(same | other | unknown, reason)"""
    asked, text = ASKED.get(question), words(label); basis = None
    if asked is None: return "unknown", "question not covered"
    for kind, pattern in (("noncontrolling interests only", MINORITY), ("including noncontrolling interests", INCLUSIVE), ("parent", PARENT)):
        if pattern.search(text): basis, text = kind, pattern.sub("", text).strip(); break
    found = next(((p, m) for p, m in PHRASES if re.search(rf"\b{p}\b", text)), None)
    if not found: return "unknown", "no known measure in the label"
    rest = [w for w in re.sub(rf"\b{found[0]}\b", " ", text, count=1).split() if w not in NEUTRAL]
    if found[1] != asked: return "other", f"another measure: {found[1]}"
    if rest: return "other", "more than the asked measure: " + " ".join(rest)
    if basis in ("including noncontrolling interests", "noncontrolling interests only") and asked == "net_income": return "other", "another accounting basis"
    return "same", "unqualified net income: the accounting check must still decide" if asked == "net_income" and basis is None else None


if __name__ == "__main__":
    # Names NOT seen in the saved answers: written before looking at the result, to see whether the lists only fit the known labels.
    CASES = {"same": [("Q_REV_001", x) for x in ("total_net_sales", "Consolidated total revenues", "company_net_operating_revenues", "reported_sales")] + [("Q_OPI_001", x) for x in ("income_from_operations", "consolidated_operating_earnings", "GAAP operating profit")] + [("Q_NET_001", x) for x in ("net_income_attributable_to_common_shareholders", "net_earnings_attributable_to_parent")] + [("Q_OCF_001", x) for x in ("net_cash_provided_by_operating_activities", "cash_flows_from_operations")] + [("Q_OPM_001", "operating_profit_margin"), ("Q_INV_001", "total_inventories"), ("Q_AR_001", "accounts_receivable")],
        "not same": [("Q_REV_001", x) for x in ("iphone_net_sales", "same_store_sales", "comparable_sales", "organic_net_revenue", "cost_of_sales", "deferred_revenue", "americas_net_sales", "licensed_store_revenue", "cost_of_revenue", "sales_volume", "service_revenue")] + [("Q_OPI_001", x) for x in ("adjusted_operating_income", "operating_margin", "ebitda", "north_america_operating_income", "gross_profit", "operating_expenses", "income_before_taxes", "other_operating_net")] + [("Q_NET_001", x) for x in ("net_income_including_noncontrolling_interests", "net_income_attributable_to_noncontrolling_interests", "adjusted_net_income", "income_before_income_taxes", "earnings_per_share")] + [("Q_OCF_001", x) for x in ("free_cash_flow", "cash_used_in_investing_activities", "changes_in_working_capital", "operating_cash_flow_excluding_tax_payments")] + [("Q_INT_001", x) for x in ("interest_expense_net", "net_interest_expense", "interest_income")] + [("Q_NPM_001", x) for x in ("consolidated", "net_income", "operating_margin")] + [("Q_INV_001", "inventory_write_downs"), ("Q_AR_001", "receivables_turnover")]}
    CASES["same"] += [("Q_NET_001", "net_earnings_attributable_to_rtx_common_shareowners"), ("Q_REV_001", "group_revenues"), ("Q_INT_001", "total_interest_expense"), ("Q_OPI_001", "company_operating_income")]  # second batch, written after the first one found an error
    CASES["not same"] += [("Q_NET_001", x) for x in ("net_loss_attributable_to_redeemable_noncontrolling_interests", "net_income_before_minority_interests", "net_income_from_continuing_operations", "comprehensive_income")] + [("Q_REV_001", x) for x in ("net_sales_growth_in_europe", "revenue_per_user", "unearned_revenue", "data_center_revenue")] + [("Q_OPI_001", x) for x in ("segment_operating_income", "operating_income_excluding_restructuring", "corporate_operating_loss")] + [("Q_OCF_001", "operating_cash_flow_from_discontinued_operations"), ("Q_INT_001", "capitalized_interest_expense")]
    wrong = [(want, q, x, compare(q, x)) for want, xs in CASES.items() for q, x in xs if (compare(q, x)[0] == "same") != (want == "same")]
    print(sum(map(len, CASES.values())), "unseen names,", len(wrong), "wrong"); [print(" ", w) for w in wrong]
