"""Numerical anchoring of financial scope (experiment only; the engine is not modified). Definitions: PLAN.zh-TW.md.

scope(quote, passage, qid, filing) answers one question: do the amounts in the claim show that the claim is about the
consolidated company? It never judges the cause. cause_check() is a separate, weaker screen for the causal part.
Every unclear situation returns a refusal with a reason."""
import collections, re
from datetime import date
from decimal import Decimal as D
from bs4 import BeautifulSoup
import s3_scope as S
from s3_metric_alignment import _COMPILED as LEXICON, QUESTION_METRIC

# ---------------------------------------------------------------- metric and accounting-basis compatibility
REV = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
METRIC = {"Q_REV_001": "revenue", "Q_OPI_001": "operating_income", "Q_NET_001": "net_income", "Q_OCF_001": "operating_cash_flow", "Q_INT_001": "interest_expense", "Q_INV_001": "inventory"}
OCF = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
CONCEPTS = {"revenue": ("income", REV), "operating_income": ("income", ["OperatingIncomeLoss"]),
            "net_income:parent": ("income", ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"]),
            "net_income:unqualified": ("income", ["NetIncomeLoss", "ProfitLoss"]),
            "operating_cash_flow": ("flow", OCF[:1]), "inventory": ("balance", ["InventoryNet"]),
            "interest_expense:gross": ("income", ["InterestExpense", "InterestExpenseNonoperating"]),
            "interest_expense:net": ("income", ["InterestIncomeExpenseNonoperatingNet", "InterestIncomeExpenseNet"])}
CORE = {"income": [{"NetIncomeLoss", "ProfitLoss"}, {"EarningsPerShareBasic", "EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted"}],
        "flow": [set(OCF), {"NetIncomeLoss", "ProfitLoss", "NetCashProvidedByUsedInFinancingActivities", "NetCashProvidedByUsedInFinancingActivitiesContinuingOperations"}],  # may continue in a second table
        "balance": [{"Assets"}, {"LiabilitiesAndStockholdersEquity"}]}
# Spaces are removed first, because some filings split a title across tags ("STATEM ENTS"). "Consolidated financial statements" is not a title.
TITLE = re.compile(r"consolidated(?:condensed)?(?:statements?of|incomestatements?|balancesheets?|resultsofoperations|cashflows?statements?)|statements?ofconsolidated(?:income|operations|earnings|cashflows?|financialposition)")
squash = lambda x: re.sub(r"[^a-z]", "", x.lower())
LOCAL_AXIS = re.compile(r"Segment|ProductOrService|Geograph|LegalEntity|MajorCustomer|SubsidiarySale|Franchise", re.I)
PLACES = [("operating_cash_flow", re.compile(r"\bcash\s+flows?\s+(?:provided\s+by|from|generated\s+(?:by|from))\s+(?:operating\s+activities|operations)\b|\bcash\s+(?:provided\s+by|from)\s+operations\b", re.I))] + [(name, rx) for name, rx in LEXICON] + [("inventory", re.compile(r"\binventor(?:y|ies)\b", re.I))]

# ---------------------------------------------------------------- language of a claim
CAUSE = re.compile(r"\b(?:due\s+(?:primarily\s+|mainly\s+|largely\s+|in\s+part\s+)?to|driven\s+(?:primarily\s+|mainly\s+|largely\s+)?by|(?<!income )(?<!earnings )(?<!loss )(?<!income\) )(?<!loss\) )(?<!Income )(?<!Earnings )(?<!Loss )attribut\w+\s+(?:primarily\s+)?to|"
                   r"(?:as\s+a\s+)?result(?:ed|ing|s)?\s+(?:primarily\s+)?(?:of|from)|because|reflect\w*|relat\w+\s+(?:primarily\s+)?to|led\s+by|benefit\w*\s+from|"
                   r"(?:partially\s+|more\s+than\s+)?offset\s+by|caused\s+by|owing\s+to|including|impacted\s+by|on\s+(?:higher|lower|strong\w*))\b", re.I)
SENTENCE = re.compile(r"(?<=[.!?;])\s+(?=[A-Z(\u201c\u2022\u2013])")
UP = re.compile(r"\b(?:increas\w+|higher|rose|grew|grow\w*|up|improv\w+|exceed\w+)\b", re.I)
DOWN = re.compile(r"\b(?:decreas\w+|lower|declin\w+|fell|down|reduc\w+|drop\w+)\b", re.I)
PARTIAL_PERIOD = re.compile(r"\b(?:first|second|third|fourth)\s+(?:fiscal\s+)?quarter\b|\bquarterly\b|\b(?:three|six|nine)\s+months\b|\b(?:first|second)\s+half\b|\bfive.year\b|\bsince\s+20\d\d\b", re.I)
YEAR = re.compile(r"\b(20\d\d)\b")
# "compared to 2024" names the comparison base, not the period the claim is about.
BASE = re.compile(r"\b(?:compared\s+(?:to|with)|as\s+compared\s+(?:to|with)|from|over|versus|vs\.?|relative\s+to|than)\s+(?:(?:the\s+)?(?:fiscal\s+)?(?:years?\s+)?(?:ended\s+\w+\s+\d+,?\s+)?)?20\d\d\b", re.I)
TAIL_YEAR = re.compile(r"^\s*,?\s*(?:in|for|during|at|as\s+of)\s+(?:the\s+)?(?:fiscal\s+)?(?:years?\s+)?(?:ended\s+)?(?:\w+\s+\d+,?\s+)?(20\d\d)\b", re.I)
about_years = lambda text: set(YEAR.findall(BASE.sub(" ", text)))
INCOMPATIBLE = re.compile(r"\b(?:adjusted|organic\w*|constant.currency|core|non-gaap|underlying|comparable|comp|pro\s+forma|normalized|segments?|before|excluding|discontinued)\b", re.I)
# Words that may stand directly before the metric name without narrowing it. Anything else is a qualifier ("cloud revenue").
PLAIN = set("the our total consolidated reported company companys s in of and for that a an fiscal year years increase increased decrease decreased change changes growth "
            "decline was were is its by overall annual full from we generated had to with as compared higher lower net this ended december january february march april may june july august september october november reporting".split())
NARROWED = re.compile(r"^\s*,?\s*(?:net,?\s+)?(?:from|of|for|in|at|within|by|on)\s+(?!(?:approximately\s+|about\s+|nearly\s+)?\$|(?:our\s+)?(?:fiscal|20\d\d|the\s+(?:fiscal\s+)?(?:years?|twelve|current|prior|same|company\b)))", re.I)
AMOUNT = re.compile(r"(?P<cur>US\s?\$|USD\s?|[A-Z]{1,3}\$|\$|\u20ac|\u00a3|\u00a5)\s?(?P<n>\d[\d,]*(?:\.\d+)?)(?:\s+|-)?(?P<unit>billion|million|thousand|trillion)?(?P<after>[^.;$]{0,28})", re.I)
UNIT = {"trillion": 12, "billion": 9, "million": 6, "thousand": 3, None: 0}
FOREIGN = re.compile(r"^\s*(?:Canadian|Australian|Hong Kong|Singapore|New Zealand|Taiwan)\b", re.I)
GENERIC = {"product", "products", "service", "services", "other", "others", "member", "all other", "corporate", "total", "sales", "revenue", "operating", "reportable segment", "operating segments",
           "reportable", "operating segment", "non us", "customer", "customers", "royalty", "license", "domestic", "foreign", "segment", "all other segments", "corporate and other"}


def clean(html):
    return " ".join(BeautifulSoup(html, "html.parser").get_text(" ").split())


class Filing:
    """Facts of one filing that are proven consolidated, and the local facts that could be mistaken for them."""

    def __init__(self, html):
        self.issues = []
        meta = lambda n: [clean(x) for x in re.findall(rf'<ix:non(?:Numeric|Fraction)\b[^>]*name="dei:{n}"[^>]*>(.*?)</ix:non(?:Numeric|Fraction)>', html, re.I | re.S)]
        names, ciks = {S.normalize(x) for x in meta("EntityRegistrantName")}, {x.lstrip("0") for x in meta("EntityCentralIndexKey")}
        self.names, self.combined = names, len(names) > 1 or len(ciks) > 1
        self.name_words = {w for n in names for w in n.split()}
        units = {m[1]: m[2] for m in re.finditer(r"<(?:xbrli:)?unit\b[^>]*id=\"([^\"]+)\"[^>]*>(.*?)</(?:xbrli:)?unit>", html, re.S | re.I)}
        usd = {u for u, b in units.items() if re.search(r"iso4217:USD\b", b, re.I) and "divide" not in b.lower()}
        ctx, idents = {}, collections.Counter()
        for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:xbrli:)?context>", html, re.S | re.I):
            b = m[2]; g = lambda k: (re.search(rf"<(?:xbrli:)?{k}>\s*([\d-]+)", b, re.I) or [None, None])[1]
            cik = (re.search(r"identifier[^>]*>\s*0*(\d+)", b, re.I) or [None, None])[1]; idents[cik] += 1
            ctx[m[1]] = (g("startDate"), g("endDate") or g("instant"), tuple(sorted(re.findall(r'dimension="([^"]+)"[^>]*>\s*(?:<[^>]+>\s*)?([^<\s]+)', b))), cik)
        self.cik = idents.most_common(1)[0][0] if idents else None
        if len(ciks) == 1 and ciks != {self.cik}: self.issues.append("cik_mismatch")
        if not ciks and len(idents) > 1: self.issues.append("several_context_entities")
        facts, shares = [], []                                                             # per-share facts only help to recognise the income statement
        for m in re.finditer(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", html, re.S | re.I):
            at = {k.lower(): v for k, v in re.findall(r'([\w:]+)="([^"]*)"', m[1])}; c = ctx.get(at.get("contextref"))
            if c and at.get("name", "").split(":")[-1] in CORE["income"][1] and not c[2] and c[3] == self.cik: shares.append((m.start(), at["name"].split(":")[-1], c))
            if not c or at.get("unitref") not in usd or c[3] != self.cik or not c[1]: continue
            text = re.sub(r"<[^>]+>|[,\s]|&#160;", "", m[2])
            if re.search("zero|nocontent", at.get("format", ""), re.I) or text in {"-", "\u2014", "\u2013"}: text = "0"
            if not re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", text): continue
            v = D(text) * D(10) ** int(at.get("scale") or 0) * (-1 if at.get("sign") == "-" else 1)
            dec = at.get("decimals", "INF"); facts.append((m.start(), at["name"].split(":")[-1], c, v, None if dec.upper() == "INF" else -int(dec)))
        end = self._period_end(meta("DocumentPeriodEndDate"), ctx)
        self.cur, self.prior = end, self._prior(facts, end)
        self.year, self.prior_year = self._years(meta("DocumentFiscalYearFocus"))
        self.statements = {k: [] for k in CORE}
        for a, b in self._tables(html):
            inside = [f for f in facts if a <= f[0] < b and not f[2][2]]
            have = {f[1] for f in inside + [x for x in shares if a <= x[0] < b] if f[2][1] == self.cur and self._annual(f[2], None)}
            for kind, core in CORE.items():
                if not all(have & group for group in core): continue
                title = [m[0] for m in TITLE.finditer(squash(clean(html[max(0, a - 6000):a])[-300:]) + "|" + squash(clean(html[a:b])[:200]))]
                if title and (kind != "flow" or re.search("cashflow", squash(clean(html[max(0, a - 6000):a])[-300:]) + squash(clean(html[a:b])[:200]))):
                    self.statements[kind].append(inside)
        self.rows, self.ambiguous = {}, set()
        for key, (kind, concepts) in CONCEPTS.items():
            found = collections.defaultdict(lambda: collections.defaultdict(set)); prec = {}
            for table in self.statements[kind]:
                for _, name, c, v, p in table:
                    if name in concepts and c[1] in (self.cur, self.prior) and self._annual(c, kind): found[name][c[1]].add(v); prec[name] = max(prec.get(name, 0), p or 0)
            for name, by in found.items():
                if any(len(x) > 1 for x in by.values()): self.ambiguous.add(name); continue
                if len(by) == 2:
                    a, b = next(iter(by[self.cur])), next(iter(by[self.prior]))
                    if name.startswith("InterestIncomeExpense"): a, b = -a, -b
                    self.rows.setdefault(key, {})[name] = {"cur": a, "prior": b, "change": a - b, "precision": prec[name]}
        # Two different revenue totals on the face of the statement: the filing itself does not say which one is meant.
        if len({(r["cur"], r["prior"]) for r in self.rows.get("revenue", {}).values()}) > 1: self.ambiguous.add("revenue"); self.rows.pop("revenue")
        self.local, self.members = self._local(facts)

    @staticmethod
    def _annual(c, kind):
        if c[0] is None: return kind in (None, "balance")
        return kind != "balance" and 350 <= (date.fromisoformat(c[1]) - date.fromisoformat(c[0])).days <= 380

    @staticmethod
    def _period_end(meta, ctx):
        ends = collections.Counter(c[1] for c in ctx.values() if c[0] and c[1] and not c[2] and 350 <= (date.fromisoformat(c[1]) - date.fromisoformat(c[0])).days <= 380)
        return max(ends) if ends else None

    def _prior(self, facts, end):
        ends = collections.Counter(f[2][1] for f in facts if not f[2][2] and end and 350 <= (date.fromisoformat(end) - date.fromisoformat(f[2][1])).days <= 380)
        return ends.most_common(1)[0][0] if ends else None

    def _years(self, focus):
        y = {x for x in focus if re.fullmatch(r"20\d\d", x)}
        if len(y) == 1: n = int(next(iter(y)))
        elif self.cur: n = int(self.cur[:4])
        else: return None, None
        return str(n), str(n - 1)

    @staticmethod
    def _tables(html):
        stack, out = [], []
        for m in re.finditer(r"<(/?)table\b", html, re.I):
            if not m[1]: stack.append(m.start())
            elif stack:
                a = stack.pop()
                if not stack: out.append((a, m.end()))
        return out

    def _local(self, facts):
        """Annual facts for a segment, product, area or entity: {(concept, dims): row}, and the names of those members."""
        by, members = collections.defaultdict(lambda: collections.defaultdict(set)), set()
        for _, name, c, v, _p in facts:
            if not c[2]: continue
            loc = [m for a, m in c[2] if LOCAL_AXIS.search(a)]
            for m in loc:
                w = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", re.sub(r"(?:Segment)?s?Member$", "", m.split(":")[-1]))
                if S.normalize(w) not in GENERIC and len(w) > 2 and ":" in m and not m.startswith("country:"): members.add(re.sub(r"\band\b ?", "", S.normalize(w)).strip())
            if loc and c[1] in (self.cur, self.prior): by[(name, c[2])][c[1]].add(-v if name.startswith("InterestIncomeExpense") else v)
        out = {}
        for k, x in by.items():
            if len(x.get(self.cur, ())) == 1 and len(x.get(self.prior, ())) == 1:
                a, b = next(iter(x[self.cur])), next(iter(x[self.prior])); out[k] = {"cur": a, "prior": b, "change": a - b, "precision": 0}
        return out, {m for m in members if m and m not in self.names}


# ---------------------------------------------------------------- reading one claim
def amounts(text):
    out = []
    for m in AMOUNT.finditer(text):
        cur, after = m["cur"].upper().replace(" ", ""), m["after"] or ""
        if re.match(r"\s*(?:per|a)\b(?!\s+(?:year|result))", after, re.I) and re.match(r"\s*(?:per\b|a\s+(?:share|barrel|ton|gallon))", after, re.I): continue
        ok = cur in ("$", "US$", "USD") and not FOREIGN.match(after)
        n = m["n"].rstrip(",").replace(",", ""); dec = len(n.split(".")[1]) if "." in n else 0; e = UNIT[(m["unit"] or "").lower() or None]
        out.append({"at": m.start(), "end": m.end() - len(after), "value": D(n) * D(10) ** e, "step": D(10) ** (e - dec), "digits": len(n.replace(".", "").lstrip("0")), "usd": ok, "text": text[m.start():m.end() - len(after)].strip()})
    return out


def same(printed, fact, precision=0):
    """The fact, rounded to the printed precision, is the printed amount. Print finer than the fact's own precision never matches."""
    return printed["usd"] and printed["step"] >= D(10) ** precision and abs(abs(fact) - printed["value"]) * 2 <= printed["step"]


def metric_places(text):
    """[(start, end, metric)], most specific name first, without overlaps (same order as the engine's lexicon)."""
    out, rest = [], text
    for name, rx in PLACES:
        for m in list(rx.finditer(rest)): out.append((m.start(), m.end(), name)); rest = rest[:m.start()] + "\0" * (m.end() - m.start()) + rest[m.end():]
    return sorted(out)


def names_local(text, filing):
    if S.LOCAL_SCOPE_TERM.search(text) or S.REGIONAL_REVENUE.search(text): return True
    x = " " + re.sub(r"\band\b ?", "", S.normalize(text)) + " "
    return any(" " + m + " " in x for m in filing.members)


def claim_of(sentence):
    """The part that states what changed: everything before the first causal phrase."""
    return CAUSE.split(sentence, maxsplit=1)[0]


def assigned_years(claim, am):
    """The year each amount belongs to: right after it ("$5 million in 2025"), or the only year since the previous amount
    ("for 2025 was $5 million"); "for 2025 and 2024 was $5 million and $4 million" maps in order."""
    out, cut, listed = {}, 0, []
    for a in am:
        t = TAIL_YEAR.match(claim[a["end"]:]); between = YEAR.findall(BASE.sub(" ", re.split(r"\b(?:compared|versus|vs)\b", claim[cut:a["at"]], flags=re.I)[-1]))
        if t and not between: out[a["at"]] = t[1]
        elif len(between) == 1: out[a["at"]] = between[0]
        elif len(between) > 1: listed = between[:]; out[a["at"]] = listed.pop(0)
        else: out[a["at"]] = t[1] if t else listed.pop(0) if listed else None
        cut = a["end"] + (t.end() if t and not between else 0)
    return out


def match_claim(claim, qid, filing, rows, plain_only=True):
    """(strength, concept, detail) or (None, reason, detail) for one claim against one set of rows."""
    want = METRIC[qid]; places = metric_places(claim); mine = [p for p in places if p[2] == want]
    if not mine: return None, "metric_not_named", {}
    am = [a for a in amounts(claim)]
    if not am: return None, "no_amount", {}
    start, end, _ = mine[0]
    if places[0][2] != want: return None, "other_metric_is_subject", {}
    last = next((p[0] for p in places if p[0] > start and p[2] != want), len(claim))
    am = [a for a in am if a["at"] < last]                                           # amounts of another metric are not ours
    if not am: return None, "no_amount", {}
    if any(not a["usd"] for a in am): return None, "currency_not_usd", {}
    span = claim[max(0, start - 40):end + 25]
    if INCOMPATIBLE.search(span): return None, "incompatible_metric", {}
    before = re.findall(r"[A-Za-z][A-Za-z.&-]*", claim[:start]); w = S.normalize(before[-1]).replace(" ", "") if before else ""
    if plain_only and w and w not in PLAIN and w not in filing.name_words: return None, "qualified_metric", {"word": before[-1]}
    if plain_only and NARROWED.match(claim[end:]) and not (want == "net_income" and re.match(r"\s*attributable", claim[end:], re.I)): return None, "qualified_metric", {"word": claim[end:end + 30].strip()}
    kind = want
    near = claim[max(0, start - 8):end + 12]
    if want == "net_income": kind += ":parent" if re.match(r"[^$]{0,6}attributable\s+to\s+(?!(?:the\s+)?non-?controlling)", claim[end:], re.I) else ":unqualified"
    if want == "net_income" and re.match(r"[^$]{0,6}attributable\s+to\s+(?:the\s+)?non-?controlling", claim[end:], re.I): return None, "incompatible_metric", {}
    if want == "interest_expense":
        if re.search(r"interest\s+expense\s+and\s+other|interest\s+and\s+other", claim, re.I): return None, "incompatible_metric", {}
        kind += ":net" if re.search(r"\bnet\s+interest\s+expense|interest\s+expense\s*,?\s*(?:-|\u2013|\u2014)?\s*net\b", near, re.I) else ":gross"
    if want == "revenue" and "revenue" in filing.ambiguous: return None, "ambiguous_fact", {}
    use = rows(kind)
    if not use: return None, "no_consolidated_fact", {"kind": kind}
    if PARTIAL_PERIOD.search(claim): return None, "period_not_annual", {}
    years = about_years(claim)
    if years and filing.year not in years: return None, "period_mismatch", {"years": sorted(years)}
    up, down = bool(UP.search(claim)), bool(DOWN.search(claim)); reasons = []
    for concept, r in use.items():
        c, p, d, prec = r["cur"], r["prior"], r["change"], r["precision"]
        if want == "net_income" and (c < 0) != bool(re.search(r"\bnet\s+\(?loss", claim, re.I)): reasons.append("sign_mismatch"); continue
        if c < 0 or p < 0: reasons.append("negative_value"); continue
        C, P = [a for a in am if same(a, c, prec) and a["digits"] >= 2], [a for a in am if same(a, p, prec) and a["digits"] >= 2]
        X = [a for a in am if d and same(a, d, prec) and a["digits"] >= 2]
        stated = [a for a in am if re.search(r"\b(?:increas\w+|decreas\w+|declin\w+|rose|fell|grew|up|down|change)\s+(?:by\s+|of\s+)?(?:approximately\s+)?$", claim[:a["at"]], re.I)]
        pairs = [(a, b) for a in C for b in P if a["value"] != b["value"]]
        wrong_way = (d > 0 and down and not up) or (d < 0 and up and not down)
        if pairs:
            a, b = pairs[0]
            year = assigned_years(claim, am)
            if b["at"] < a["at"] and not re.search(r"\bfrom\s+(?:approximately\s+)?$", claim[:b["at"]], re.I): reasons.append("order_mismatch"); continue
            if a["at"] < b["at"] and re.search(r"\bfrom\s+(?:approximately\s+)?$", claim[:a["at"]], re.I) and re.search(r"\bto\s+(?:approximately\s+)?$", claim[:b["at"]], re.I): reasons.append("order_mismatch"); continue
            if year[a["at"]] not in (None, filing.year) or year[b["at"]] not in (None, filing.prior_year): reasons.append("period_mismatch"); continue
            if wrong_way: reasons.append("direction_mismatch"); continue
            if stated and not any(same(s, d, prec) for s in stated): reasons.append("stated_change_conflicts"); continue
            return "LEVELS", concept, {"amounts": [a["text"], b["text"]], "also_change": bool(X), "digits": min(a["digits"], b["digits"])}
        if X:
            if not (up or down): reasons.append("no_direction"); continue
            if wrong_way or (up and down): reasons.append("direction_mismatch"); continue
            if X[0] not in stated and not re.search(r"\b(?:increase|decrease|decline|change|growth|improvement|reduction)\b", claim, re.I): reasons.append("not_a_change_amount"); continue
            return "CHANGE", concept, {"amounts": [X[0]["text"]], "one_level": bool(C or P), "digits": X[0]["digits"]}
        reasons.append("amounts_do_not_match")
    return None, reasons[0] if reasons else "amounts_do_not_match", {}


def scope(quote, passage, qid, filing, path=()):
    """Scope decision for one quote. status: 'LEVELS' | 'CHANGE' | None."""
    if qid not in METRIC: return {"status": None, "reason": "metric_not_supported"}
    if filing.combined: return {"status": None, "reason": "several_registrants"}
    if filing.issues: return {"status": None, "reason": filing.issues[0]}
    if quote not in passage: return {"status": None, "reason": "quote_not_verbatim"}
    members = lambda h: any(" " + m + " " in " " + re.sub(r"\band\b ?", "", S.normalize(h)) + " " for m in filing.members)
    sentences, first = SENTENCE.split(quote), None
    weak = ("metric_not_named", "no_amount")                                               # report the most informative refusal
    for i, s in enumerate(sentences):
        claim = claim_of(s); st, concept, more = match_claim(claim, qid, filing, lambda k: filing.rows.get(k))
        if not st:
            if first is None or (first[0] in weak and concept not in weak): first = (concept, more)
            continue
        local_h = [h for h in path[1:] if members(h)] + [h for h in path[-1:] if S.LOCAL_SCOPE_TERM.search(h)]
        if local_h: return {"status": None, "reason": "local_heading", "heading": local_h[0], "sentence": s}
        if names_local(claim, filing): return {"status": None, "reason": "local_scope_in_claim", "sentence": s}
        # The same words and amounts must not also fit a segment, product, area or entity (unless it equals the whole company).
        whole = next(r[concept] for r in filing.rows.values() if concept in r)
        kind_names = {c for k, v in CONCEPTS.items() if k.split(":")[0] == METRIC[qid] for c in v[1]}
        clash = [dims for (c, dims), r in filing.local.items() if c in kind_names and (r["cur"], r["prior"]) != (whole["cur"], whole["prior"])
                 and not all(re.search("ConsolidationItems", a) for a, _ in dims) and match_claim(claim, qid, filing, lambda k: {"x": r})[0] in (("LEVELS",) if st == "LEVELS" else ("LEVELS", "CHANGE"))]
        if clash: return {"status": None, "reason": "ambiguous_local_match", "local": [list(x) for x in clash[0]], "sentence": s}
        if st == "CHANGE" and filing.year not in YEAR.findall(passage) and not (path and filing.year in YEAR.findall(path[-1])): return {"status": None, "reason": "period_not_shown", "sentence": s}
        # Another sentence of the quote that is itself about a segment is not covered by this anchor.
        for j, o in enumerate(sentences):
            if j != i and names_local(claim_of(o), filing): return {"status": None, "reason": "mixed_local_sentence", "sentence": o}
            if j != i and (y := about_years(claim_of(o))) and filing.year not in y and (CAUSE.search(o) or UP.search(o) or DOWN.search(o)): return {"status": None, "reason": "mixed_period_sentence", "sentence": o}
        return {"status": st, "reason": "number_anchor", "concept": concept, "sentence": s, "index": i, **more}
    return {"status": None, "reason": first[0] if first else "metric_not_named", **(first[1] if first else {})}


ANAPHOR = re.compile(r"^(?:[\u2022\u2013-]\s*)?(?:The|This|These|Such|Our)\s+(?:\w+\s+){0,3}?(?:increase|decrease|decline|change|growth|improvement|reduction)s?\b", re.I)
EMPTY = re.compile(r"^\W*(?:the\s+)?(?:following|factors?\s+(?:described|discussed|noted|mentioned)|items?\s+(?:described|discussed|noted)|reasons?\s+(?:described|discussed))\b", re.I)


def cause_check(quote, result):
    """Separate from scope: is there any causal text tied to the anchored claim? True never means the cause is sufficient."""
    if not result.get("status"): return False, "scope_not_confirmed"
    ss = SENTENCE.split(quote); i = result["index"]
    for s in [ss[i]] + [x for x in ss[i + 1:i + 2] if ANAPHOR.match(x)]:
        m = CAUSE.search(s)
        while m and m[0].lower() == "including": m = CAUSE.search(s, m.end())
        if m:
            rest = s[m.end():]
            if EMPTY.match(rest) or rest.rstrip().endswith(":") or len(re.findall(r"[A-Za-z]{2,}", rest)) < 2: return False, "refers_elsewhere"
            return True, "causal_text_present"
    return False, "no_causal_text"
