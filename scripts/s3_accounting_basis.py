"""BC-61: veto net-income evidence whose accounting basis does not match R1 (net income attributable to parent).

Two parts, both deterministic and offline:
- income_statement_basis reads the original consolidated income statement for every compared period and reports
  whether net income including noncontrolling interests (ProfitLoss) differs from net income attributable to the
  parent (NetIncomeLoss). Only positive evidence counts: a missing ProfitLoss alone never proves the two are equal.
- basis_check classifies which net-income measure an authorized excerpt names and can only withdraw an
  authorization. It never raises a support level and never authorizes evidence that was already rejected.
"""
import re
from decimal import Decimal, InvalidOperation

PARENT_BASIS = "net income attributable to parent"
SEMANTIC_REVIEW = "semantic_review_required"  # B1: same marker as s3_metric_alignment
CONCEPTS = {"us-gaap:profitloss": "including_nci", "us-gaap:netincomeloss": "attributable_to_parent",
            "us-gaap:netincomelossattributabletononcontrollinginterest": "nci"}


def _amount(tag):
    text = " ".join(tag.stripped_strings).replace(",", "").replace(" ", "")
    if "fixed-zero" in (tag.get("format") or "") or text in {"-", "—", "–"}:
        return Decimal(0)
    try:
        value = Decimal(text) * (Decimal(10) ** int(tag.get("scale", "0")))
    except (InvalidOperation, ValueError):
        return None
    return -value if tag.get("sign") == "-" else value


def income_statement_basis(soup, cik, periods, structured):
    """Compare ProfitLoss, NetIncomeLoss and the NCI line for each period end in `periods`."""
    _, matches = structured.find_statements(soup)
    tables = soup.find_all("table")
    indexes = matches.get("income") or []
    if not indexes:
        return {"status": "unknown", "reason": "Consolidated income statement not located.", "tables": [], "periods": {}}
    contexts = structured.read_contexts(soup, cik)
    found = {end: {} for end in periods}
    for index in indexes:
        for tag in tables[index - 1].find_all("ix:nonfraction"):
            name = CONCEPTS.get(tag.get("name", "").lower())
            context = contexts.get(tag.get("contextref"))
            if not name or not context or not context[0] or context[1] not in found:
                continue
            found[context[1]].setdefault(name, set()).add(_amount(tag))
    result = {}
    for end, values in found.items():
        if any(None in v or len(v) != 1 for v in values.values()):
            result[end] = {"status": "unknown", "reason": "Ambiguous or unreadable net income fact."}
            continue
        v = {k: next(iter(x)) for k, x in values.items()}
        parent, total, nci = v.get("attributable_to_parent"), v.get("including_nci"), v.get("nci")
        if parent is None:
            status, reason = "unknown", "NetIncomeLoss not found for this period."
        elif (nci is not None and nci != 0) or (total is not None and total != parent):
            status, reason = "differ", "Net income including noncontrolling interests differs from net income attributable to parent."
        elif (total is not None and total == parent) or (nci is not None and nci == 0):
            status, reason = "equal", "The statement shows the two measures are equal."
        else:
            status, reason = "unknown", "No ProfitLoss or noncontrolling-interest line; equality is not shown."
        result[end] = {"status": status, "reason": reason, **{k: str(x) for k, x in v.items()}}
    states = {r["status"] for r in result.values()}
    overall = "nci_present" if "differ" in states else "no_nci" if states == {"equal"} else "unknown"
    return {"status": overall, "tables": indexes, "periods": result,
            "reason": {"nci_present": "At least one compared period shows noncontrolling interests.",
                       "no_nci": "Every compared period shows the two measures are equal.",
                       "unknown": "The statement does not show the relationship for every compared period."}[overall]}


NET = r"net (?:income|earnings|loss|\(loss\) income|income \(loss\))"
NCI_TERM = r"(?:the )?non-?controlling interests?"
PARENT = re.compile(rf"\b{NET} attributable to (?!{NCI_TERM}\b)\w|\battributable to (?:common )?(?:share|stock)holders\b", re.I)
INCLUSIVE = re.compile(rf"\bconsolidated {NET}\b|\b{NET},? including {NCI_TERM}\b", re.I)
NCI_ONLY = re.compile(rf"\b{NET} attributable to {NCI_TERM}\b", re.I)
GENERIC = re.compile(rf"\b{NET}\b", re.I)


def named_bases(text):
    """Which net-income measures the text names: parent, including_nci, nci, unqualified."""
    found = set()
    for kind, pattern in (("nci", NCI_ONLY), ("including_nci", INCLUSIVE), ("parent", PARENT)):
        if pattern.search(text):
            found.add(kind)
            text = pattern.sub(" ", text)
    if GENERIC.search(text):
        found.add("unqualified")
    return found


def basis_check(role, quote, section_path, statement):
    """Return (role, reason, check). The check may only set role to None."""
    named = named_bases(quote)
    if named == {"unqualified"} and section_path:
        heading = named_bases(section_path[-1]) - {"unqualified"}
        if heading:
            named = heading | {"from_heading"}
    status = statement.get("status", "unknown")
    if not named:
        return role, None, None
    kinds = named - {"from_heading"}
    if "parent" in kinds and kinds & {"including_nci", "nci"}:
        verdict = "unconfirmed_accounting_basis"
    elif "nci" in kinds:
        verdict = "accounting_basis_mismatch"
    elif "parent" in kinds and "unqualified" in kinds and status != "no_nci":
        # F1: parent and unqualified net income in one excerpt; the unqualified one may be another measure.
        verdict = SEMANTIC_REVIEW
    elif "parent" in kinds or status == "no_nci":
        verdict = None
    elif "including_nci" in kinds:
        verdict = "accounting_basis_mismatch" if status == "nci_present" else "unconfirmed_accounting_basis"
    else:
        verdict = "unconfirmed_accounting_basis"
    check = {"required_basis": PARENT_BASIS, "evidence_basis": sorted(named), "income_statement": status,
             "result": verdict or "aligned", "review_item": review_item(verdict, kinds, statement) if verdict else None}
    if role is None or verdict is None:
        return role, None, check
    return None, verdict, check


def review_item(verdict, kinds, statement):
    values = "; ".join(f"{end}: attributable to parent {p.get('attributable_to_parent', 'n/a')}, "
                       f"including NCI {p.get('including_nci', 'n/a')}, NCI {p.get('nci', 'n/a')}"
                       for end, p in sorted((statement.get("periods") or {}).items()))
    shown = f" Income statement: {values}." if values else " Income statement values unavailable."
    if verdict == "accounting_basis_mismatch":
        return ("The excerpt explains net income including noncontrolling interests (or the noncontrolling share), "
                "but the question uses net income attributable to the parent." + shown +
                " Confirm in the filing whether management explains the attributable figure before using this excerpt.")
    if verdict == SEMANTIC_REVIEW:
        return ("The excerpt names net income attributable to the parent and also net income without a basis; the "
                "question uses net income attributable to the parent." + shown +
                " Sol must confirm that the excerpt explains the attributable figure; otherwise it is not used.")
    what = ("names both bases" if "parent" in kinds else
            "names consolidated net income, but the statement does not show whether it equals the attributable figure"
            if "including_nci" in kinds else "says net income without stating its basis")
    return (f"The excerpt {what}; the question uses net income attributable to the parent." + shown +
            " Confirm the basis in the original filing before using this excerpt.")
