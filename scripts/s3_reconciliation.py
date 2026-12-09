"""Conservative original-statement verification for annual cash-flow reconciliation."""
import re
from dataclasses import replace
from decimal import Decimal, InvalidOperation
from urllib.parse import quote
from bs4 import BeautifulSoup

def standalone_interest_label(label):
    """Accept only explicit expense labels; ambiguous net/other scope stays unverified."""
    text = re.sub(r"\s+", " ", label.casefold()).strip(" :")
    return bool(re.fullmatch(
        r"interest expense(?:,?\s+net of (?:the )?(?:portion |amounts? )?capitalized|,?\s+net of capitalized interest)?",
        text,
    ))

def reconciliation(html, filing, current, cik, structured, income_basis=None):
    soup=BeautifulSoup(html,"html.parser")
    statements, matches=structured.find_statements(soup)
    if "flow" not in statements:
        return {"status":"data_unavailable","reason":"A unique consolidated cash flow statement was not found."}
    index,table=statements["flow"]
    contexts=structured.read_contexts(soup,cik)
    units={u.get("id") for u in soup.find_all("xbrli:unit")
           if [structured.normalized(x).lower() for x in u.find_all("xbrli:measure")]==["iso4217:usd"]}
    rows=structured.table_rows(table)
    def rows_with(concept):
        return [i for i,r in enumerate(rows) if any(t.get("name","").lower()==concept and
                contexts.get(t.get("contextref"),(None,None))[1]==current for t in r.find_all("ix:nonfraction"))]
    names={t.get("name","").lower() for t in table.find_all("ix:nonfraction")}
    start=rows_with("us-gaap:profitloss")
    start_concept=None  # recorded only when the BC-57 fallback is used
    # BC-57: NetIncomeLoss may start the reconciliation only when neither the cash flow statement nor the
    # income statement (BC-61 reading) shows a noncontrolling interest. An unknown income statement basis is
    # disclosed, not assumed away; the exact sum to operating cash flow below still verifies every line.
    if not start and "us-gaap:profitloss" not in names:
        if any("noncontrollinginterest" in n for n in names):
            return {"status":"data_unavailable","reason":"NetIncomeLoss fallback refused: noncontrolling interest appears in the cash flow statement."}
        income_status=(income_basis or {}).get("status","unknown")
        if income_status=="nci_present":
            return {"status":"data_unavailable","reason":"NetIncomeLoss fallback refused: the income statement shows net income attributable to noncontrolling interests."}
        start=rows_with("us-gaap:netincomeloss")
        start_concept={"expected":"us-gaap:ProfitLoss","used":"us-gaap:NetIncomeLoss","income_statement_basis":income_status,
            "fallback_reason":("The cash flow statement has no ProfitLoss and no noncontrolling-interest fact; "
                + ("the income statement shows no noncontrolling interest." if income_status=="no_nci" else
                   "the income statement could not confirm whether a noncontrolling interest exists."))}
    end=[i for i,r in enumerate(rows) if any(t.get("name","").lower()=="us-gaap:netcashprovidedbyusedinoperatingactivities" and
         contexts.get(t.get("contextref"),(None,None))[1]==current for t in r.find_all("ix:nonfraction"))]
    if len(start)!=1 or len(end)!=1 or start[0]>=end[0]:
        return {"status":"data_unavailable","reason":"Consolidated net income and OCF rows cannot be uniquely located."}
    extracted=[]
    for ri in range(start[0],end[0]+1):
        row=rows[ri]
        tags=[t for t in row.find_all("ix:nonfraction") if contexts.get(t.get("contextref"),(None,None))[1]==current]
        if len(tags)!=1:
            if not tags and not row.find("ix:nonfraction"):
                continue
            return {"status":"data_unavailable","reason":f"Row {ri+1} has missing or ambiguous current-period fact."}
        tag=tags[0]
        beginning,ending=contexts[tag["contextref"]]
        if not beginning or tag.get("unitref") not in units or not tag.get("id"):
            return {"status":"data_unavailable","reason":f"Row {ri+1} has missing annual context, USD unit, or source anchor."}
        cell=tag.find_parent(["td","th"])
        raw=structured.normalized(tag).replace(",","").replace(" ","")
        rendered=structured.normalized(cell).replace(",","").replace(" ","").replace("$","").replace("\u2212","-")
        if not re.fullmatch(r"\d+(?:\.\d+)?",raw) or rendered not in (raw,"("+raw+")","-"+raw):
            return {"status":"data_unavailable","reason":f"Row {ri+1} has an ambiguous rendered value."}
        try:
            scale=int(tag.get("scale","0"))
            if scale not in (0,3,6,9):raise ValueError("unsupported scale")
            amount=Decimal(raw)*(Decimal(10)**scale)*(-1 if rendered.startswith(("(","-")) else 1)
        except (ValueError,InvalidOperation):
            return {"status":"data_unavailable","reason":f"Row {ri+1} has an unsupported amount or scale."}
        labelcell=row.find(["td","th"])
        label=structured.normalized(labelcell) if labelcell else ""
        if not label:
            return {"status":"data_unavailable","reason":f"Row {ri+1} has no label."}
        extracted.append({"label":label,"concept":tag.get("name"),"value":str(amount),
                          "unit":"USD","period_start":beginning,"period_end":ending,
                          "context_id":tag["contextref"],"evidence_id":f"{filing['accession']}-t{index:04d}-r{ri+1:03d}",
                          "source_url":filing["source_url"]+"#"+quote(tag["id"])})
    if len(extracted)<3 or len({r["period_start"] for r in extracted})!=1:
        return {"status":"data_unavailable","reason":"Reconciliation rows do not share one annual period."}
    total=sum(Decimal(r["value"]) for r in extracted[:-1])
    if total!=Decimal(extracted[-1]["value"]):
        return {"status":"data_unavailable","reason":"Rendered reconciliation items do not sum exactly to operating cash flow.",
                "calculated":str(total),"reported":extracted[-1]["value"]}
    return {"status":"verified","statement":"Consolidated statement of cash flows",
            "period_start":extracted[0]["period_start"],"period_end":current,"rows":extracted,**({"start_concept":start_concept} if start_concept else {}),
            "sum_usd":str(total),"reason":"Original consolidated statement rows, presentation signs, USD, annual context and sum verified."}

def validate_facts(html,cik,facts,structured,filing_url=None):
    soup=BeautifulSoup(html,"html.parser")
    contexts=structured.read_contexts(soup,cik)
    statements,statement_candidates=structured.find_statements(soup)
    tables=soup.find_all("table")
    titles={"income":("consolidated statements of income","consolidated statements of operations"),
            "balance":("consolidated balance sheets","consolidated balance sheet"),
            "flow":("consolidated statements of cash flows","consolidated statement of cash flows")}
    for kind,candidates in statement_candidates.items():
        if kind in statements:
            continue
        matched=[]
        for i in candidates:
            table=tables[i-1]
            prior=[structured.normalized(n).lower() for n in table.find_all_previous(["div","p"],limit=50)
                   if not n.find(["div","p","table"]) and not n.find_parent("table")]
            headings=[t for t in prior if t in sum(titles.values(),())]
            if headings and headings[0] in titles[kind]:
                matched.append((i,table))
        if len(matched)==1:
            statements[kind]=matched[0]
    statement_for={"revenue":"income","operating_income":"income","net_income":"income",
                   "interest_expense":"income","operating_cash_flow":"flow",
                   "accounts_receivable":"balance","inventory":"balance","current_assets":"balance",
                   "current_liabilities":"balance","current_long_term_debt":"balance",
                   "noncurrent_long_term_debt":"balance"}
    units={u.get("id") for u in soup.find_all("xbrli:unit")
           if [structured.normalized(x).lower() for x in u.find_all("xbrli:measure")]==["iso4217:usd"]}
    verified=[];rejected=[]
    for fact in facts:
        matches=[]; scope_issues=[]
        concept=fact.concept if ":" in fact.concept else "us-gaap:"+fact.concept
        statement=statements.get(statement_for.get(fact.name))
        if statement is None:
            rejected.append({"name":fact.name,"period_end":fact.period_end,"reason":"Required consolidated statement could not be uniquely located."})
            continue
        for tag in statement[1].find_all("ix:nonfraction",attrs={"name":concept}):
            if contexts.get(tag.get("contextref"))!=(fact.period_start,fact.period_end) or tag.get("unitref") not in units:
                continue
            try:
                val=Decimal(structured.normalized(tag).replace(",",""))*(Decimal(10)**int(tag.get("scale","0")))
                if tag.get("sign")=="-":val=-val
            except (InvalidOperation,ValueError):
                continue
            if val==Decimal(str(fact.value)) and tag.get("id"):
                anchor=(filing_url or fact.source_url)+"#"+quote(tag["id"])
                if fact.name=="interest_expense":
                    row=tag.find_parent("tr")
                    first=row.find(["td","th"],recursive=False) if row else None
                    label=structured.normalized(first) if first else ""
                    if not standalone_interest_label(label):
                        scope_issues.append({"label":label,"source_url":anchor})
                        continue
                matches.append(anchor)
        if scope_issues:
            rejected.append({"name":fact.name,"period_end":fact.period_end,
                             "category":"accounting_scope_mismatch",
                             "reason":"Original statement label does not establish standalone interest expense; review required.",
                             "source_rows":scope_issues})
            continue
        if matches:
            verified.append(replace(fact,source_url=matches[0]) if filing_url else fact)
        else:
            rejected.append({"name":fact.name,"period_end":fact.period_end,"reason":"Company Facts value was not matched to same-period consolidated USD iXBRL."})
    return verified,rejected
