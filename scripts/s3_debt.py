"""Source-bound discovery and reconciliation for the long-term debt question."""
import re
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from urllib.parse import quote

from bs4 import BeautifulSoup
from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.ingestion.sec import CONCEPTS
from s3_concept_discovery import key

DEBT_MAPPING = {
    "current_long_term_debt": {"label_aliases": ("Current maturities of long-term debt", "Current portion of long-term debt")},
    "noncurrent_long_term_debt": {"label_aliases": ("Long-term debt", "Long-term debt, noncurrent")},
}

def normalized(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))

def discover_labels(html, company, missing, structured):
    filing = company["filing"]
    cik = company["cik"]
    soup = BeautifulSoup(html, "html.parser")
    contexts = structured.read_contexts(soup, cik)
    statements, matches = structured.find_statements(soup)
    tables = soup.find_all("table")
    if "balance" in statements:
        selected = [statements["balance"]]
    else:
        selected = []
        for i in matches["balance"]:
            table = tables[i - 1]
            headings = [normalized(structured.normalized(n)) for n in table.find_all_previous(["div", "p"], limit=50)
                        if not n.find(["div", "p", "table"]) and not n.find_parent("table")]
            if "consolidated balance sheets" in headings or "consolidated balance sheet" in headings:
                selected.append((i, table))
    units = {u.get("id") for u in soup.find_all("xbrli:unit")
             if [structured.normalized(m).lower() for m in u.find_all("xbrli:measure")] == ["iso4217:usd"]}
    all_records, issues = [], []
    for name, end in missing:
        aliases = DEBT_MAPPING.get(name, {}).get("label_aliases", ())
        detail = {"name":name,"period_end":end,"statement":"consolidated balance sheet","label_aliases":aliases}
        issues.append({**detail, "category":"concept_not_found","reason":"No eligible fact for the mapped Company Facts concept."})
        records = []
        if not aliases:
            issues.append({**detail,"category":"label_aliases_not_configured","reason":"No label aliases configured."})
        for index, table in selected if len(selected) == 1 else []:
            for row in structured.table_rows(table):
                cell = row.find(["td","th"])
                label = structured.normalized(cell) if cell else ""
                if normalized(label) not in {normalized(a) for a in aliases}:
                    continue
                for tag in row.find_all("ix:nonfraction"):
                    concept, anchor = tag.get("name"), tag.get("id")
                    scale = tag.get("scale","0")
                    if (not concept or not anchor or contexts.get(tag.get("contextref")) != (None,end)
                            or tag.get("unitref") not in units or scale not in {"0","3","6","9"}
                            or tag.get("sign") not in {None,"-"}):
                        continue
                    raw = structured.normalized(tag).replace(",","").replace(" ","")
                    visible = structured.normalized(tag.find_parent(["td","th"])).replace(",","").replace(" ","").lstrip("$")
                    if not re.fullmatch(r"\d+(?:\.\d+)?",raw) or visible != raw or tag.get("sign")=="-":
                        continue
                    value = Decimal(raw) * 10**int(scale)
                    fact = FinancialFact(filing["ticker"],filing["ticker"],str(cik),0,None,end,name,concept,
                                         int(value),"USD",filing["accession"],filing["filing_date"],filing["source_url"])
                    records.append({"candidate_id":key(fact,concept,filing["source_url"]),"ticker":filing["ticker"],
                       "cik":cik,"accession":filing["accession"],"metric":name,"original_concept":CONCEPTS.get(name),
                       "candidate_concept":concept,"label":label,"period_start":None,"period_end":end,
                       "value":str(value),"unit":"USD","scale":scale,"context_id":tag["contextref"],
                       "filing_url":filing["source_url"],"anchor":filing["source_url"]+"#"+quote(anchor),
                       "statement_table":index,"match":"exact" if label in aliases else "normalized",
                       "discovery_path":"label","status":"pending_approval",
                       "checks":{"entity":True,"accession":True,"period":True,"dimensions":True,"unit":True,
                                 "scale":True,"statement_location":True,"company_facts_amount":"unavailable",
                                 "finance_lease_scope":"requires human review","accounting_equivalence":"requires human review"}})
        if not records:
            issues.append({**detail,"category":"candidate_not_found",
                           "reason":"No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed."})
        elif len(records)>1:
            issues.append({**detail,"category":"multiple_candidate_conflict","reason":"Multiple original rows match."})
        all_records.extend(records)
    for record in all_records:
        if record["metric"] not in DEBT_MAPPING:
            continue
        peers=[r for r in all_records if r["period_end"]==record["period_end"] and r["metric"] in DEBT_MAPPING]
        if len(peers)!=2 or len({r["metric"] for r in peers})!=2:
            continue
        total=sum(Decimal(r["value"]) for r in peers)
        record["corroboration"]=[]
        for tag in soup.find_all("ix:nonfraction",attrs={"name":"us-gaap:LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities"}):
            if contexts.get(tag.get("contextref"))!=(None,record["period_end"]) or tag.get("unitref") not in units or not tag.get("id"):
                continue
            try:
                amount=Decimal(structured.normalized(tag).replace(",",""))*10**int(tag.get("scale","0"))
            except (ValueError,InvalidOperation):
                continue
            if amount==total and tag.get("sign") is None:
                record["corroboration"].append({"value":str(amount),"source_url":filing["source_url"]+"#"+quote(tag["id"])})
    return all_records,issues

def approved_labels(records, mappings, company, period_map, issues):
    approved=[]
    filing=company["filing"]
    found={r["candidate_id"] for r in records}
    missing={(i["name"],i["period_end"]) for i in issues if i["category"]=="concept_not_found"}
    for review in mappings:
        if (review.get("status")=="approved" and review.get("discovery_path")=="label"
                and review.get("accession")==filing["accession"] and review.get("ticker")==filing["ticker"]
                and (review.get("metric"),review.get("period_end")) in missing and review["candidate_id"] not in found):
            issues.append({"name":review["metric"],"period_end":review["period_end"],"category":"data_unavailable",
                           "reason":"The approved candidate could not be reproduced from the original statement."})
    for record in records:
        reviews=[m for m in mappings if m["candidate_id"]==record["candidate_id"] and m.get("status")=="approved"]
        if not reviews:
            continue
        fields=("ticker","cik","accession","metric","period_end","candidate_concept","value","unit","anchor","filing_url")
        if (len(reviews)!=1 or any(reviews[0].get(k)!=record[k] for k in fields)
                or not all(reviews[0].get(k) for k in ("reviewer","review_reason","reviewed_at"))
                or reviews[0].get("finance_lease_scope") not in {"included","excluded"}
                or any(x["category"]=="multiple_candidate_conflict" and x["name"]==record["metric"]
                       and x["period_end"]==record["period_end"] for x in issues)):
            issues.append({"name":record["metric"],"period_end":record["period_end"],
                           "category":"data_unavailable","reason":"Approved candidate failed scope or source revalidation."})
            continue
        approved.append(FinancialFact(record["ticker"],record["ticker"],str(company["cik"]).zfill(10),
            period_map[record["period_end"]]["fiscal_year"],None,record["period_end"],record["metric"],
            record["candidate_concept"],int(Decimal(record["value"])),record["unit"],record["accession"],
            company["filing"]["filing_date"],record["anchor"]))
    if len({m.get("finance_lease_scope") for m in mappings if m["candidate_id"] in
           {r["candidate_id"] for r in records if any(f.source_url==r["anchor"] for f in approved)}})>1:
        issues.append({"name":"long_term_debt","category":"multiple_candidate_conflict","reason":"Approved finance lease scopes differ."})
        return []
    return approved

def structured_financing(html, company, facts, end, adapter):
    """Verify long-term-only financing rows against statement and same-filing XBRL."""
    filing=company["filing"]
    soup=BeautifulSoup(html,"html.parser")
    statements,_=adapter.find_statements(soup)
    if "flow" not in statements:
        return []
    contexts=adapter.read_contexts(soup,company["cik"])
    units={u.get("id") for u in soup.find_all("xbrli:unit")
           if [adapter.normalized(x).lower() for x in u.find_all("xbrli:measure")]==["iso4217:usd"]}
    gaap=facts.get("facts",{}).get("us-gaap",{})
    results=[]
    for kind,concept in (("issuance","ProceedsFromIssuanceOfLongTermDebt"),("repayment","RepaymentsOfLongTermDebt")):
        hits=[]
        for row in adapter.table_rows(statements["flow"][1]):
            for tag in adapter.amount_facts(row):
                if adapter.concept(tag)==concept and contexts.get(tag.get("contextref"),(None,None))[1]==end:
                    hits.append((row,tag))
        if len(hits)!=1:
            return []
        row,tag=hits[0]
        if not tag.get("id"):
            return []
        checked_row=deepcopy(row)
        checked_gaap=gaap
        if kind=="repayment":
            # XBRL repayment normally reports a positive magnitude; the statement shows an outflow.
            clone=checked_row.find(id=tag["id"])
            if clone.get("sign") is None:
                clone["sign"]="-"
                entries=gaap.get(concept,{}).get("units",{}).get("USD",[])
                checked_gaap={concept:{"units":{"USD":[{**entry,"val":-entry["val"]} for entry in entries]}}}
        values,_=adapter.verify_row(checked_row,{concept},contexts,units,[end],False,None,
            checked_gaap,filing["accession"],filing["filing_date"],filing["source_url"])
        if not values:
            return []
        fact=values[end]
        amount=Decimal(fact["usd"])
        if (kind=="issuance" and amount<0) or (kind=="repayment" and amount>0):
            return []
        results.append({"kind":kind,"value":int(abs(amount)),"period":end,"source_url":fact["citation"],
            "text":adapter.normalized(row.find(["td","th"]))+f": {amount} USD, year ended {end}.",
            "period_start":fact["period_start"],"concept":concept})
    return results if len({x["period_start"] for x in results})==1 else []

def financing(html, fy, url):
    soup=BeautifulSoup(html,"html.parser")
    patterns=(rf"During {fy}, the Company had issuances of debt of .*?long-term debt issuances of \$([\d,]+) million",
              rf"During {fy}, the Company made payments of debt of .*?payments of long-term debt of \$([\d,]+) million")
    result=[]
    for kind, pattern in zip(("issuance","repayment"),patterns):
        hits=[]
        for node in soup.find_all(["div","p"]):
            if node.find(["div","p","table"]):
                continue
            excerpt=" ".join(" ".join(node.stripped_strings).split())
            match=re.search(pattern,excerpt,re.I)
            if match:
                hits.append({"kind":kind,"value":int(match[1].replace(",",""))*1000000,
                             "period":fy,"source_url":url+"#:~:text="+quote(excerpt[:100], safe=""),"text":excerpt})
        if len(hits)!=1:
            return []
        result.append(hits[0])
    return result

def calculate(facts, dates, flows):
    selected=[[f for f in facts if f["name"]==name and f["period_end"]==end
               and f["period_start"] is None and f["unit"]=="USD" and "#" in f["source_url"]]
              for end in dates for name in DEBT_MAPPING]
    if any(len(rows)!=1 for rows in selected):
        return {"status":"data_unavailable","reason":"Both approved, verified debt components are required for each period.","metrics":[],"evidence":[]}
    rows=[x[0] for x in selected]
    prior,current=(sum(Decimal(str(r["value"])) for r in rows[i:i+2]) for i in (0,2))
    evidence=[{"id":r["accession"]+"-"+r["source_url"].split("#")[-1],"source_url":r["source_url"],
               "text":f"{r['name']}: {r['value']} USD on {r['period_end']}"} for r in rows]
    metrics=[]
    def metric(id,label,value,period,unit,sources):
        metrics.append({"kind":"financial_metric","metric_id":id,"label":label,"value":str(value),"unit":unit,
                        "period":period,"evidence_ids":[s["id"] for s in sources],"source_urls":[s["source_url"] for s in sources]})
    metric("debt-prior","Long-term debt including current portion",prior,dates[0],"USD",evidence[:2])
    metric("debt-current","Long-term debt including current portion",current,dates[1],"USD",evidence[2:])
    metric("debt-change","Change in long-term debt",current-prior,dates,"USD",evidence)
    if prior:
        metric("debt-yoy","Long-term debt YoY change",(current-prior)/prior*100,dates,"%",evidence)
    output={"status":"verified" if prior else "data_unavailable","reason":"Both carrying balances verified." if prior else "Prior debt is zero; growth rate is unavailable.","metrics":metrics,"evidence":evidence}
    if len(flows)==2:
        financing_sources=[{"id":"debt-mdna-"+x["kind"],"source_url":x["source_url"],"text":x["text"]} for x in flows]
        residual=current-prior-flows[0]["value"]+flows[1]["value"]
        output["reconciliation"]={"status":"partial","residual_usd":str(residual),"issuance_usd":flows[0]["value"],
            "repayment_usd":flows[1]["value"],"evidence":financing_sources,
            "reason":f"Preliminary residual USD {residual}. Carrying-value adjustments and financing scope require reconciliation."}
    return output
