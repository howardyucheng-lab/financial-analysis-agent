"""Objective scope checks used when authorizing S3 report evidence."""
import re
from bs4 import BeautifulSoup


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def filing_scope_definitions(html):
    """Collect explicitly defined subsets from the filing's visible glossary."""
    soup = BeautifulSoup(html, "html.parser")
    definitions = {}
    for node in soup.find_all(["div", "p"]):
        if node.find(["div", "p", "table"]) or node.find_parent(["table", "ix:hidden", "ix:header"]):
            continue
        text = " ".join(" ".join(node.stripped_strings).split())
        match = re.fullmatch(r"(?:\d+\.\s*)?([^—–]{2,90}?)\s*[—–]\s*(.+)", text)
        if not match:
            continue
        label, definition = match.groups()
        if re.search(r"\band its subsidiaries,? excluding\b|\b(?:is|means) (?:our |the )?(?:reportable |operating )?segment\b",
                     definition, re.I):
            definitions[normalize(label)] = definition
    return definitions


def investigation_scope(question, definitions):
    """Prefer an explicit question scope. The existing company question bank is consolidated."""
    if question.get("financial_scope"):
        return normalize(question["financial_scope"])
    text = " " + normalize(question["question"]) + " "
    names = [name for name in definitions if " " + name + " " in text]
    if len(names) == 1 and " consolidated " not in text:
        return names[0]
    return "consolidated"


REGIONAL_REVENUE = re.compile(
    r"\b(Americas|North America|Europe|Greater China|Japan|Rest of Asia Pacific|United States)\s+(?:net\s+)?(?:sales|revenues?)\b",
    re.I,
)
CONSOLIDATED = re.compile(r"\b(?:consolidated|company-wide) (?:operating cash flow|(?:net )?(?:sales|revenue|income)|operating (?:income|margin)|financial (?:results|statements)|total (?:assets|liabilities)|current (?:assets|liabilities))\b", re.I)
EXPLICIT_LINK = re.compile(r"\b(?:contribut\w+ to|reduc\w+|increas\w+|decreas\w+|led to|drove|affect\w+|impact\w+)\s+(?:part of\s+|the\s+|a\s+|an\s+|our\s+|(?:increase|decrease|decline|change) in\s+)*consolidated\b", re.I)
UNMAPPED_LOCAL_SCOPE = re.compile(r"\b(?:segment|division|business unit|region)\b", re.I)

def unmapped_local_scope_decision(path, quote):
    """Restrict a visibly local named scope when a consolidated claim is also present."""
    normalized_quote=" "+normalize(quote)+" "
    hints=[h for h in path if UNMAPPED_LOCAL_SCOPE.search(h) and " "+h+" " in normalized_quote]
    if not hints or not CONSOLIDATED.search(quote):
        return None
    # Require the local scope and an explicit consolidated contribution in the
    # same sentence. A separate consolidated statement does not create a link.
    for sentence in re.split(r"(?<=[.!?])\s+",quote):
        normalized_sentence=" "+normalize(sentence)+" "
        uncertain_or_negated=re.search(r"\b(?:not|never|neither|may|might|could|would|if)\b|\bfailed to\b",sentence,re.I)
        if (not uncertain_or_negated and any(" "+h+" " in normalized_sentence for h in hints)
                and EXPLICIT_LINK.search(sentence)):
            return "partial", "explicit_subset_contribution"
    return None, "unconfirmed_financial_scope"


def authorization_role(source, span, target, definitions, *, regional_revenue=False):
    """Return a scope decision based on filing language and verified heading identities."""
    quote = span["quote"]
    path = [normalize(x) for x in source.get("section_path", [])]
    subset = next((x for x in reversed(path) if x in definitions), None)
    region = REGIONAL_REVENUE.search(quote)
    if region and subset is None:
        subset = normalize(region[1])
    if subset:
        if target == subset:
            return span["support"], "matching_subset"
        if target == "consolidated":
            attributed = re.search(
                r"\battribut\w+\s+(?:part of\s+)?(?:the\s+)?(?:decline|increase|decrease|change) in consolidated\b[^.!?]{0,120}\bto\b",
                quote,re.I,
            )
            if EXPLICIT_LINK.search(quote) or attributed:
                return "partial", "explicit_subset_contribution"
            if regional_revenue and region:
                return "partial", "regional_revenue_only"
        return None, "different_financial_scope"
    if target=="consolidated":
        local_decision=unmapped_local_scope_decision(path,quote)
        if local_decision is not None:
            return local_decision
    if CONSOLIDATED.search(quote) or any(
        re.fullmatch(r"consolidated (?:results(?: of operations)?|cash flows?|financial statements|balance sheets?)", x)
        for x in path
    ):
        return (span["support"], "explicit_consolidated") if target == "consolidated" else (None, "different_financial_scope")
    if target == "consolidated" and company_level_section(path, quote, definitions):
        return span["support"], "company_level_section"
    return None, "unconfirmed_financial_scope"


# BC-56: MD&A headings that discuss the whole company. Only the deepest heading counts,
# so a segment or region nested below one of these is never inherited.
COMPANY_LEVEL_HEADING = re.compile(
    r"(?:summary of results|financial highlights|results of operations(?: fiscal \d{4} compared to fiscal \d{4}"
    r"| \d{4} compared (?:to|with) \d{4})?|liquidity and capital resources|financial condition liquidity and capital resources"
    r"|cash flows?|operating activities)"
)
LOCAL_SCOPE_TERM = re.compile(
    r"\b(?:segments?|divisions?|business units?|regions?|regional|reportable|international|domestic|corporate and other"
    r"|north america|latin america|latam|americas|europe|emea|amea|asia|pacific|china|japan|u\.?s\.? market|united states"
    r"|subsidiar\w+|franchise\w*)\b",
    re.I,
)


def company_level_section(path, quote, definitions):
    """Accept a company-wide MD&A heading only when the quote names no local scope."""
    if len(path) < 2 or not re.search(r"\bitem 7\b|\bmd a\b", path[0]):
        return False
    if not COMPANY_LEVEL_HEADING.fullmatch(path[-1]):
        return False
    if LOCAL_SCOPE_TERM.search(quote) or REGIONAL_REVENUE.search(quote):
        return False
    normalized_quote = " " + normalize(quote) + " "
    return not any(" " + name + " " in normalized_quote for name in definitions)


def ocf_direction(quote):
    """Identify a direction only when the text explicitly attaches it to OCF."""
    match = re.search(
        r"\b(?:operating cash flow|cash (?:provided by|from) operating activities)\b"
        r"(?:[^.!?;]|\.(?=\d)){0,100}?\b(increased|decreased|rose|fell|up|down)\b",
        quote, re.I,
    )
    if not match:
        return None
    return 1 if match[1].lower() in {"increased", "rose", "up"} else -1
