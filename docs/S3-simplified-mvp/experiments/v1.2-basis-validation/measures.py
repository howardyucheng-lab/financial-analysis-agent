"""Experiment only, not used by the engine. One place that knows which measure a question asks for. Three users: the requirement text for the model
(step 2), the authorization (step 1) and, later, the report. The model's own `target_basis` is never read.
  MATCH     the label names the asked measure, for the whole company, on the right accounting basis
  MISMATCH  it names something else: another measure, a ratio or an amount instead, a net figure, one segment, another accounting basis
  UNKNOWN   it cannot be read, or the accounting basis cannot be confirmed. Never treated as MATCH
MATCH is necessary, not sufficient: period, reason, quote, scope and accounting checks of the engine still apply.   python measures.py   runs the name test"""
import re
NAMES = {  # measure -> the ways a short label may name it
    "revenue": ("net operating revenue", "operating revenue", "net revenue", "net sale", "revenue", "sale"),
    "operating margin": ("operating income margin", "operating profit margin", "operating margin rate", "operating margin"),
    "operating income": ("income from operation", "operating income", "operating profit", "operating earning"),
    "net margin": ("net income margin", "net profit margin", "net margin"), "net income": ("net income", "net earning", "net profit"),
    "interest expense": ("interest expense",), "inventory": ("ending inventory", "inventory"), "receivables": ("account receivable", "trade receivable", "receivable"),
    "operating cash flow": ("net cash provided by operating activity", "cash provided by operating activity", "cash flow from operating activity", "cash flow from operation", "cash from operating activity", "operating cash flow"),
    # not asked for by any question, listed so that they are recognised as something else
    "gross margin": ("gross margin", "gross profit"), "SG&A": ("selling general and administrative expense", "sga expense", "sg a expense"), "other operating income or expense": ("other operating net",), "operating loss": ("operating loss",),
    "earnings per share": ("earning per share", "eps"), "free cash flow": ("free cash flow",), "EBITDA": ("ebitda",), "interest income": ("interest income",), "working capital": ("working capital",), "cost of sales": ("cost of sale", "cost of revenue"), "operating expenses": ("operating expense",)}
ASKED = {"Q_REV_001": "revenue", "Q_OPI_001": "operating income", "Q_OPM_001": "operating margin", "Q_NPM_001": "net margin", "Q_NET_001": "net income", "Q_INT_001": "interest expense", "Q_OCF_001": "operating cash flow", "Q_INV_001": "inventory", "Q_AR_001": "receivables"}
UNSUPPORTED = ("Q_INV_002", "Q_OCF_002", "Q_OCF_003", "Q_CA_001", "Q_CA_002", "Q_CL_001", "Q_CL_002", "Q_DEBT_001")  # today's behaviour is kept
IN_WORDS = {"revenue": "total net revenue", "operating income": "consolidated operating income (the amount, not the margin)", "operating margin": "consolidated operating margin (the ratio, not the amount)", "net margin": "net margin (the ratio, not the amount)",
            "net income": "net income attributable to the parent company's shareholders", "interest expense": "interest expense (gross, not net of interest income)", "operating cash flow": "net cash provided by operating activities", "inventory": "the total inventory balance", "receivables": "the accounts receivable balance"}
NEUTRAL = {"consolidated", "total", "company", "companywide", "reported", "gaap", "overall", "group", "s", "the"}  # change neither the measure nor the scope
QUALIFIERS = set("net gross adjusted organic comparable core underlying constant currency segment division unit region regional product service brand store same growth rate ratio percentage percent margin per share volume price before after excluding including from in of continuing discontinued operation working capital capitalized accrued deferred unearned unbilled cost write down turnover day allowance domestic international foreign".split())
MINORITY = re.compile(r"\b(attributable to|applicable to) (the )?(redeemable )?(noncontrolling|non controlling|minority) interest.*$")
INCLUSIVE = re.compile(r"\b(before|including|inclusive of|and) (earning attributable to )?(the )?(noncontrolling|non controlling|minority|nci)\b.*$")
PARENT = re.compile(r"\b(attributable to|available to|applicable to) .*$")  # after MINORITY: whatever is left is the company or its shareholders
PHRASES = sorted(((p, m) for m, ps in NAMES.items() for p in ps), key=lambda x: -len(x[0]))


def words(label):
    w = [x for x in re.split(r"[^a-z0-9]+", str(label).lower()) if x]
    return " ".join(x[:-3] + "y" if x.endswith("ies") else x[:-1] if x.endswith("s") and len(x) > 3 and not x.endswith("ss") else x for x in w)


def compare(question, label, company="", parts=(), parent_confirmed=False, no_minority=False):
    """(MATCH | MISMATCH | UNKNOWN, reason). `company`: registrant name; `parts`: segment names of the filing; for net income only:
    `parent_confirmed`: the quoted text itself names the parent's net income; `no_minority`: the income statement shows that both measures are equal."""
    asked, text, basis = ASKED.get(question), words(label), None
    if asked is None: return None, "question not supported: today's rule is kept"
    for kind, pattern in (("minority", MINORITY), ("including minority", INCLUSIVE), ("parent", PARENT)):
        if pattern.search(text): basis, text = kind, pattern.sub("", text).strip(); break
    found = next(((p, m) for p, m in PHRASES if re.search(rf"\b{p}\b", text)), None)
    if not found: return "UNKNOWN", "no known measure in the label"
    if found[1] != asked: return "MISMATCH", f"another measure: {found[1]}"
    rest = [w for w in re.sub(rf"\b{found[0]}\b", " ", text, count=1).split() if w not in NEUTRAL and w not in words(company).split()]
    if rest: return ("MISMATCH", "narrower or adjusted: " + " ".join(rest)) if set(rest) & QUALIFIERS or any(set(rest) <= set(words(p).split()) for p in parts) else ("UNKNOWN", "unknown words: " + " ".join(rest))
    if asked == "net income":
        if basis == "minority" or basis == "including minority" and not no_minority: return "MISMATCH", "another accounting basis"
        if not (parent_confirmed or no_minority): return "UNKNOWN", "accounting basis not confirmed"  # also when the model itself says "attributable to parent": only the text or the statement can show it
    return "MATCH", None


STANDARD = ("Count a passage only if the filing itself gives a reason for the change in {0} from the comparison period to the current period. A reason given for something else is related information, support none: another measure, a component, a segment, "
            "a ratio instead of an amount or an amount instead of a ratio, a net instead of a gross figure, or net income before noncontrolling interests. An effect on the current period alone, without a comparison, is related information too. "
            "Headings and surrounding text may establish the comparison period, but never supply a reason the filing does not state. Partial means a stated reason for part of the change in {0} itself.")
def requirement(question, today): return today if question not in ASKED else f"{today} {STANDARD.format(IN_WORDS[ASKED[question]])}"


if __name__ == "__main__":
    yes = {"Q_REV_001": "total_net_sales|Consolidated total revenues|company_net_operating_revenues|group_revenues|coca_cola_net_revenue", "Q_OPI_001": "income_from_operations|consolidated_operating_earnings|GAAP operating profit", "Q_OCF_001": "net_cash_provided_by_operating_activities|cash_flows_from_operations|consolidated_cash_flow_from_operating_activities",
           "Q_NET_001": "net_income_attributable_to_common_shareholders|net_earnings_attributable_to_rtx_common_shareowners", "Q_OPM_001": "operating_profit_margin|consolidated_operating_margin_rate", "Q_INV_001": "total_inventories", "Q_AR_001": "accounts_receivable", "Q_INT_001": "total_interest_expense"}
    no = {"Q_REV_001": "iphone_net_sales|same_store_sales|organic_net_revenue|cost_of_sales|deferred_revenue|americas_net_sales|licensed_store_revenue|sales_volume|data_center_revenue|average_selling_price|net_revenue_per_user", "Q_OPI_001": "adjusted_operating_income|operating_margin|ebitda|north_america_operating_income|gross_profit|operating_expenses|income_before_taxes|segment_operating_income|corporate_operating_loss|constant_currency_operating_income",
          "Q_NET_001": "net_income|net_income_including_noncontrolling_interests|net_income_attributable_to_noncontrolling_interests|adjusted_net_income|net_earnings_before_earnings_attributable_to_noncontrolling_interests|earnings_per_share|net_income_from_continuing_operations|comprehensive_income", "Q_OCF_001": "free_cash_flow|adjusted_free_cash_flow|cash_used_in_investing_activities|changes_in_working_capital",
          "Q_INT_001": "interest_expense_net|net_interest_expense|interest_income|interest_expense_net_of_interest_capitalized|capitalized_interest", "Q_NPM_001": "consolidated|net_income|operating_margin", "Q_INV_001": "inventory_write_downs", "Q_OPM_001": "operating_income|segment_operating_margin|gross_margin", "Q_AR_001": "receivables_turnover"}
    rows = [(want, q, x, compare(q, x, company="The Coca-Cola Company", parent_confirmed=want)) for want, d in ((True, yes), (False, no)) for q, s in d.items() for x in s.split("|")]; wrong = [r for r in rows if (r[3][0] == "MATCH") != r[0]]
    also = [compare("Q_NET_001", "net_income", no_minority=True)[0] == "MATCH", compare("Q_NET_001", "net_income", parent_confirmed=True)[0] == "MATCH", compare("Q_NET_001", "net_income_before_noncontrolling_interests", no_minority=True)[0] == "MATCH", compare("Q_CA_002", "current_assets")[0] is None,
            compare("Q_NET_001", "net_earnings_attributable_to_devon")[0] == "UNKNOWN", compare("Q_NET_001", "net_income_attributable_to_noncontrolling_interests", parent_confirmed=True, no_minority=True)[0] == "MISMATCH"]
    print(len(rows), "names,", len(wrong), "wrong; accounting basis cases right:", sum(also), "of", len(also), "| supported", len(ASKED), "unsupported", len(UNSUPPORTED)); [print("  wrong:", w) for w in wrong]; print("longest added text:", max(len(requirement(q, "").split()) for q in ASKED), "words"); raise SystemExit(bool(wrong) or not all(also))
