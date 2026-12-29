"""Compare the measure a reason is given for with the measure the question asks for (BC-60, BC-75, BC-84, BC-90).

The second model reads the passage and names, in the existing answer field `basis`, the measure that the stated reason explains. This module
only checks that name. It reads the model's short label, never the meaning of the filing text, and it adds no field to the answer schema.
  MATCH     the label names the asked measure for the whole company, on the right accounting basis
  MISMATCH  it names something else: another measure, a ratio instead of an amount, a net figure, one segment, another accounting basis
  UNKNOWN   it cannot be read, or the accounting basis cannot be confirmed. Never treated as MATCH
MATCH is necessary, not sufficient: quote, period, support, metric and net income checks of the engine still apply.

Off unless S3_MEASURE_CHECK=on. It needs the answer of the second model, so it only acts together with S3_SECOND_REVIEW=on.
Tested first outside the engine: docs/S3-simplified-mvp/experiments/v1.2-basis-validation and v1.2-prompt-clarity-test.
"""
import html as html_text
import os
import re

from s3_scope import LOCAL_SCOPE_TERM, normalize

SWITCH, NEEDS = "S3_MEASURE_CHECK", "S3_SECOND_REVIEW"
MATCH, MISMATCH, UNKNOWN = "MATCH", "MISMATCH", "UNKNOWN"

NAMES = {  # measure -> the ways a short label may name it
    "revenue": ("net operating revenue", "operating revenue", "net revenue", "net sale", "revenue", "sale"),
    "operating margin": ("operating income margin", "operating profit margin", "operating margin rate", "operating margin"),
    "operating income": ("income from operation", "operating income", "operating profit", "operating earning"),
    "net margin": ("net income margin", "net profit margin", "net margin"),
    "net income": ("net income", "net earning", "net profit"),
    "interest expense": ("interest expense",),
    "inventory": ("ending inventory", "inventory"),
    "receivables": ("account receivable", "trade receivable", "receivable"),
    "operating cash flow": ("net cash provided by operating activity", "cash provided by operating activity", "cash flow from operating activity",
                            "cash flow from operation", "cash from operating activity", "operating cash flow"),
    # No question asks for these. They are listed so that they are recognised as something else.
    "gross margin": ("gross margin", "gross profit"),
    "SG&A": ("selling general and administrative expense", "sga expense", "sg a expense"),
    "other operating income or expense": ("other operating net",),
    "operating loss": ("operating loss",),
    "earnings per share": ("earning per share", "eps"),
    "free cash flow": ("free cash flow",),
    "EBITDA": ("ebitda",),
    "interest income": ("interest income",),
    "working capital": ("working capital",),
    "cost of sales": ("cost of sale", "cost of revenue"),
    "operating expenses": ("operating expense",),
}
ASKED = {"Q_REV_001": "revenue", "Q_OPI_001": "operating income", "Q_OPM_001": "operating margin", "Q_NPM_001": "net margin", "Q_NET_001": "net income",
         "Q_INT_001": "interest expense", "Q_OCF_001": "operating cash flow", "Q_INV_001": "inventory", "Q_AR_001": "receivables"}  # other questions keep today's rules
IN_WORDS = {
    "revenue": "total net revenue",
    "operating income": "consolidated operating income (the amount, not the margin)",
    "operating margin": "consolidated operating margin (the ratio, not the amount)",
    "net margin": "net margin (the ratio, not the amount)",
    "net income": "net income attributable to the parent company's shareholders",
    "interest expense": "interest expense as reported in the income statement (not net of interest income)",
    "operating cash flow": "net cash provided by operating activities",
    "inventory": "the total inventory balance",
    "receivables": "the accounts receivable balance",
}
# BC-94: words of IN_WORDS that only say where the figure is printed or what kind of figure it is. The second model may repeat them in its label.
# Whoever changes IN_WORDS must keep this in step (tests/test_s3_measure_check.py reads the whole wording back through compare()).
EXPLAINS = {m: re.compile(p) for m, p in {
    "operating income": r"\b(the )?amount( not the margin)?\b",
    "operating margin": r"\b(the )?ratio( not the amount)?\b",
    "net margin": r"\b(the )?ratio( not the amount)?\b",
    "interest expense": r"\b(as reported )?(in the )?income statement\b( not net of interest income\b)?",
    "inventory": r"\bbalance\b",
    "receivables": r"\bbalance\b",
}.items()}
# Added to the requirement the second model gets; the first model and the reports keep today's text (paid check of 2026-12-28).
REQUIREMENT = ("Partial means that the filing states a reason for part of the change in {0} itself. If a passage reports {0} but gives its reasons for another "
               "measure, for example for a ratio when the question asks about an amount, or the reverse, the support is none, not partial. In basis, name the "
               "measure that the stated reason explains, not every figure the passage mentions.")
NEUTRAL = {"consolidated", "total", "company", "companywide", "reported", "gaap", "overall", "group", "s", "the"}  # change neither the measure nor the scope
QUALIFIERS = set("net gross adjusted organic comparable core underlying constant currency segment division unit region regional product service brand store same "
                 "growth rate ratio percentage percent margin per share volume price before after excluding including from in of continuing discontinued operation "
                 "working capital capitalized accrued deferred unearned unbilled cost write down turnover day allowance domestic international foreign".split())
MINORITY = re.compile(r"\b(attributable to|applicable to) (the )?(redeemable )?(noncontrolling|non controlling|minority) interest.*$")
INCLUSIVE = re.compile(r"\b(before|including|inclusive of|and) (earning attributable to )?(the )?(noncontrolling|non controlling|minority|nci)\b.*$")
PARENT = re.compile(r"\b(attributable to|available to|applicable to) .*$")  # after MINORITY: whatever is left is the company or its shareholders
# BC-46: the income statement reports interest expense after capitalized interest. Only a figure net of interest income is another measure.
CAPITALIZED = re.compile(r"\b(net of|less) (amount |interest )?(capitalized( interest)?|interest cost capitalized)\b")
PHRASES = sorted(((p, m) for m, ps in NAMES.items() for p in ps), key=lambda x: -len(x[0]))
NOT_A_SEGMENT = set("corporate eliminations elimination other reportable unallocated reconciling items segment and".split())  # tagged like segments, but no business
CAUSE = re.compile(r"\b(?:due to|driven by|attribut\w+ to|result(?:ed|ing)? (?:from|of)|because|relat\w+ to|offset by|reflect\w*)\b", re.I)


def switched_on():
    return all(os.getenv(name, "").strip().lower() == "on" for name in (SWITCH, NEEDS))


def applies(qid):
    """The switch is on and this question has a measure to compare with."""
    return qid in ASKED and switched_on()


def requirement(qid, today):
    return f"{today} {REQUIREMENT.format(IN_WORDS[ASKED[qid]])}" if applies(qid) else today


# ---- the name
def words(label):
    found = [x for x in re.split(r"[^a-z0-9]+", str(label).lower()) if x]
    return " ".join(x[:-3] + "y" if x.endswith("ies") else x[:-1] if x.endswith("s") and len(x) > 3 and not x.endswith("ss") else x for x in found)


def names_the_parent(label):
    text = words(label or "")
    return bool(PARENT.search(text)) and not MINORITY.search(text) and not INCLUSIVE.search(text)


def compare(qid, label, company="", parts=(), parent_confirmed=False, no_minority=False):
    """(MATCH | MISMATCH | UNKNOWN, reason, code of the engine if it is not MATCH). `company`: registrant name; `parts`: segment names of the filing.
    For net income only: `parent_confirmed`: the quoted text itself names the parent's net income; `no_minority`: the income statement shows
    that both measures are equal. The model saying "attributable to parent" is not enough: only the text or the statement can show it."""
    asked, text, basis = ASKED[qid], words(label), None
    if asked in EXPLAINS:
        text = EXPLAINS[asked].sub(" ", text)
    if asked == "interest expense":
        text = CAPITALIZED.sub(" ", text)
    for kind, pattern in (("minority", MINORITY), ("including minority", INCLUSIVE), ("parent", PARENT)):
        if pattern.search(text):
            basis, text = kind, pattern.sub("", text).strip()
            break
    found = next(((p, m) for p, m in PHRASES if re.search(rf"\b{p}\b", text)), None)
    if not found:
        return UNKNOWN, "no known measure in the label", "unconfirmed_financial_metric"
    if found[1] != asked:
        return MISMATCH, f"another measure: {found[1]}", "financial_metric_mismatch"
    own = words(company).split()
    rest = [w for w in re.sub(rf"\b{found[0]}\b", " ", text, count=1).split() if w not in NEUTRAL and w not in own]
    if rest:
        if any(set(rest) <= set(words(p).split()) | {"segment"} for p in parts):
            return MISMATCH, "one part of the company: " + " ".join(rest), "different_financial_scope"
        if set(rest) & QUALIFIERS:
            return MISMATCH, "narrower or adjusted: " + " ".join(rest), "financial_metric_mismatch"
        return UNKNOWN, "unknown words: " + " ".join(rest), "unconfirmed_financial_metric"
    if asked == "net income":
        if basis == "minority" or basis == "including minority" and not no_minority:
            return MISMATCH, "another accounting basis", "accounting_basis_mismatch"
        if not (parent_confirmed or no_minority):
            return UNKNOWN, "accounting basis not confirmed", "unconfirmed_accounting_basis"
    return MATCH, None, None


# ---- the filing: what it calls its own segments (inline XBRL, not a word list)
canon = lambda x: " " + re.sub(r"\band\b ?", "", normalize(x)).strip() + " "  # noqa: E731
plain = lambda x: " ".join(html_text.unescape(re.sub(r"<[^>]+>", " ", x)).split())  # noqa: E731
heading_name = lambda x: re.sub(r" (?:segment|segments)$", "", normalize(x))  # noqa: E731


def filing_scope(html):
    """Read once per filing: {"company", "several", "headings", "parts"}; plain lists, because it is saved with the run."""
    names = re.findall(r'<ix:nonNumeric[^>]*name="dei:EntityRegistrantName"[^>]*>(.*?)</ix:nonNumeric>', html, re.I | re.S)
    tagged = re.findall(r'dimension="(?:us-gaap|srt):(?:StatementBusinessSegmentsAxis|SegmentReportingInformationBySegmentAxis)"\s*>\s*[\w-]+:(\w+?)Member', html)
    labels = set()
    for name in set(tagged):
        label = normalize(re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name).replace("And", "and"))
        if label not in {"all other segments", "corporate non segment", "intersegment elimination"}:
            labels |= {label, re.sub(r" segment$", "", label)}
    lower = set(re.findall(r"\b[a-z]{3,}\b", plain(html)))
    parts = {}
    for label in labels:
        base = re.sub(r" segment$", "", label)
        if not set(base.split()) - NOT_A_SEGMENT:
            continue
        first = base.split()[0]
        spellings = {canon(base)}
        if len(base.split()) > 1 and len(first) > 3 and first not in lower:  # never written in lower case, so it is a proper noun
            spellings.add(canon(first))
        parts[base] = sorted(spellings)
    return {"company": plain(names[0]) if names else "", "several": len({normalize(plain(n)) for n in names}) > 1,
            "headings": sorted(labels), "parts": dict(sorted(parts.items()))}


def one_segment(text, parts):
    """True when a sentence is about one segment: exactly one is named before the sentence gives its cause. Naming a segment as a
    cause, or several as a breakdown, is how filings explain a change of the whole company."""
    def named(x):
        return [k for k, spellings in parts.items() if any(s in canon(x) for s in spellings)]
    return any(len(named(CAUSE.split(s, maxsplit=1)[0])) == 1 for s in re.split(r"(?<=[.!?;])\s+", text))


# ---- the decision
def about_one_part(source, scope):
    """The passage stands under the heading of one segment or region, or the filing covers several companies: a name alone does not settle the scope."""
    path = source.get("section_path") or []
    return bool(scope["several"] or path and (heading_name(path[-1]) in scope["headings"] or LOCAL_SCOPE_TERM.search(path[-1])))


def decide(qid, link, source, target, role, reason, scope, parent_confirmed, no_minority):
    """(role, reason, record). Takes an authorization away unless the names match. It adds one only for a passage that the rules refused
    because its scope was not confirmed, when the second model confirms period and support and names the measure of the whole company."""
    if "basis" not in link:  # only the first model answered: nothing names the measure
        return None, "semantic_review_unconfirmed" if role else reason, None
    state, why, code = compare(qid, link["basis"] or "", scope["company"], scope["parts"], parent_confirmed, no_minority)
    record = {"asked": ASKED[qid], "named": link["basis"], "result": state, "detail": why, "rule_before": reason}
    if state != MATCH:
        return None, code if role or reason == "unconfirmed_financial_scope" else reason, record
    if role is None and reason == "unconfirmed_financial_scope" and target == "consolidated" and link.get("period_matches") is True and link.get("support") in ("direct", "partial"):
        quote = link["quote"]
        if quote.strip() and quote in source["text"] and not about_one_part(source, scope) and not one_segment(quote, scope["parts"]):
            return link["support"], "confirmed_by_measure", record
        record["detail"] = "the passage is about one part of the company"
    return role, reason, record
