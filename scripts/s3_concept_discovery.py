"""Discover candidate concepts. Approval records never replace original-statement checks."""
import hashlib
import json
from dataclasses import asdict,replace
from datetime import datetime,timezone
from decimal import Decimal,InvalidOperation
from pathlib import Path
from bs4 import BeautifulSoup
from financial_analysis_agent.ingestion import FinancialFact

# Closed whitelist of interchangeable us-gaap concepts per metric (BC-55). Substitution
# is automatic only when the filer reports the same value under both concepts.
EQUIVALENT_CONCEPTS={
    "revenue":frozenset({"us-gaap:Revenues","us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax",
                         "us-gaap:SalesRevenueNet"}),
}

def full_concept(concept):
    return concept if ":" in concept else "us-gaap:"+concept

def company_facts_values(company_facts,concept,fact):
    prefix,name=concept.split(":",1)
    rows=company_facts.get("facts",{}).get(prefix,{}).get(name,{}).get("units",{}).get(fact.unit,[])
    return {Decimal(str(r.get("val"))) for r in rows
            if r.get("accn")==fact.accession and r.get("form") in ("10-K","10-K/A")
            and r.get("start")==fact.period_start and r.get("end")==fact.period_end}

def equivalent_substitution(fact,matches,company_facts):
    """Return the validated candidate when it is a same-value whitelisted synonym, else None."""
    group=EQUIVALENT_CONCEPTS.get(fact.name)
    original=full_concept(fact.concept)
    if not group or original not in group or len(matches)!=1:
        return None
    record,item=matches[0]
    if record.get("status")!="pending_approval":
        return None  # A recorded human decision is never overridden.
    candidate=record["candidate_concept"]
    if candidate not in group or candidate==original or item is None:
        return None
    amount=Decimal(str(fact.value))
    # Both concepts must carry exactly this value for the same filing and period in Company Facts.
    if (company_facts_values(company_facts,original,fact)!={amount} or
            company_facts_values(company_facts,candidate,fact)!={amount}):
        return None
    if Decimal(str(item.value))!=amount or item.period_start!=fact.period_start or item.period_end!=fact.period_end:
        return None
    return item

def key(fact,concept,filing_url):
    value="|".join((fact.ticker,str(fact.cik),fact.accession,fact.name,fact.period_start or "",
                    fact.period_end,str(fact.value),concept,filing_url))
    return hashlib.sha256(value.encode()).hexdigest()

def approve(records, candidate_id, reviewer, reason, decision):
    if not reviewer.strip() or not reason.strip():
        raise ValueError("Reviewer and reason are required")
    if decision not in {"approved","rejected"}:
        raise ValueError("Unknown decision")
    matches=[r for r in records if r["candidate_id"]==candidate_id]
    if len(matches)!=1 or matches[0]["status"]!="pending_approval":
        raise ValueError("Expected exactly one pending candidate")
    matches[0].update(status=decision,reviewer=reviewer.strip(),review_reason=reason.strip(),
                      reviewed_at=datetime.now(timezone.utc).isoformat())
    return records

def approved_missing_facts(mappings, existing_facts, payload, ticker, cik, accession, filed, period_map, filing_url):
    """Find approved candidates when the original mapped Company Facts concept is absent."""
    existing={(f.name,f.period_end) for f in existing_facts}
    grouped={}
    for row in mappings:
        end=row.get("period_end")
        if (row.get("status")!="approved" or row.get("ticker")!=ticker or str(row.get("cik"))!=str(cik)
                or row.get("accession")!=accession or row.get("filing_url")!=filing_url
                or end not in period_map or row.get("unit")!="USD"
                or not row.get("reviewer") or not row.get("review_reason") or not row.get("reviewed_at")):
            continue
        key=(row.get("metric"),end)
        if key not in existing:
            grouped.setdefault(key,[]).append(row)
    results=[]; issues=[]
    for (name,end),rows in grouped.items():
        if len({(r.get("candidate_concept"),str(r.get("value"))) for r in rows})!=1:
            issues.append({"name":name,"period_end":end,"category":"multiple_candidate_conflict"})
            continue
        row=rows[0]
        full=row["candidate_concept"]
        prefix,concept=full.split(":",1) if ":" in full else ("us-gaap",full)
        entries=payload.get("facts",{}).get(prefix,{}).get(concept,{}).get("units",{}).get("USD",[])
        matches=[x for x in entries if x.get("accn")==accession and x.get("form") in ("10-K","10-K/A")
                 and x.get("filed")==filed and x.get("start")==row.get("period_start") and x.get("end")==end
                 and str(x.get("val"))==str(row.get("value"))]
        if len(matches)!=1:
            issues.append({"name":name,"period_end":end,"category":"data_unavailable",
                           "reason":"Approved candidate has no unique matching Company Facts record."})
            continue
        x=matches[0]
        results.append(FinancialFact(company=payload.get("entityName",ticker),ticker=ticker,cik=str(cik),
            fiscal_year=period_map[end]["fiscal_year"],period_start=x.get("start"),period_end=end,
            name=name,concept=full,value=x["val"],unit="USD",accession=accession,filed=filed,
            source_url=filing_url))
    return results,issues

def verified_revenue_fallback(company, existing_facts, period_map, entity_name):
    """Reuse the verified S3 revenue row when the screening mapping lacks both periods."""
    if any(f.name == "revenue" for f in existing_facts):
        return []
    requirement = company["requirements"]["Q_REV_001"]["R1"]
    if requirement["status"] != "Pass" or len(requirement["rows"]) != 1:
        return []
    row, = requirement["rows"]
    values = row["values"]
    if row["statement"] != "income" or set(values) != set(period_map) or any(
        fact["concept"] != "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
        or [Decimal(value) for value in fact["api_values"]] != [Decimal(fact["usd"])]  # BC-69: 3074100000.0 is 3074100000
        or fact["dimensions"]
        or not fact["period_start"]
        or Decimal(fact["usd"]) != Decimal(fact["usd"]).to_integral_value()
        for fact in values.values()
    ):
        return []
    filing = company["filing"]
    return [
        FinancialFact(entity_name, filing["ticker"], f'{company["cik"]:010d}', period_map[end]["fiscal_year"],
                      fact["period_start"], end, "revenue", fact["concept"], int(Decimal(fact["usd"])), "USD",
                      filing["accession"], filing["filing_date"], filing["source_url"])
        for end, fact in values.items()
    ]


def statement_revenue(html,cik,company,imported,facts,diagnostics,period_map,entity_name,structured,mappings=()):
    """BC-95: the SEC data hold two revenue amounts and the imported one is not on the income statement (Hasbro: `Revenues` of the
    segment note, with sales between segments). Use the verified income statement row instead, if it is the largest amount of that
    statement in both periods. A partial revenue line has a larger total below it and stays refused."""
    from s3_reconciliation import validate_facts
    if not imported or any(f.name=="revenue" for f in facts):
        return facts,diagnostics
    if any(r.get("metric")=="revenue" and r.get("accession")==company["filing"]["accession"] for r in mappings):
        return facts,diagnostics  # A recorded human decision is never overridden.
    candidates=verified_revenue_fallback(company,[],period_map,entity_name)
    url=company["filing"]["source_url"]
    adopted,_=validate_facts(html,cik,candidates,structured,url) if candidates else ([],[])
    if not adopted or len(adopted)!=len(period_map):
        return facts,diagnostics
    soup=BeautifulSoup(html,"html.parser")
    contexts=structured.read_contexts(soup,cik)
    usd={u.get("id") for u in soup.find_all("xbrli:unit")
         if [structured.normalized(m).lower() for m in u.find_all("xbrli:measure")]==["iso4217:usd"]}
    refused={full_concept(f.concept).lower() for f in imported}
    for fact in adopted:
        tag=soup.find("ix:nonfraction",id=fact.source_url.rsplit("#",1)[1])
        table=tag.find_parent("table") if tag else None
        if table is None:
            return facts,diagnostics
        for other in table.find_all("ix:nonfraction"):
            if other.get("unitref") not in usd or contexts.get(other.get("contextref"))!=(fact.period_start,fact.period_end):
                continue
            try:
                amount=Decimal(structured.normalized(other).replace(",",""))*(Decimal(10)**int(other.get("scale","0")))
            except (ValueError,InvalidOperation):
                continue  # a printed dash
            if other.get("name","").lower() in refused or abs(amount)>fact.value:
                return facts,diagnostics
    old={f.period_end:f for f in imported}
    notes=[{"name":"revenue","period_end":f.period_end,"category":"income_statement_revenue_used","adopted_concept":f.concept,
            "source_url":f.source_url,**({"original_concept":full_concept(old[f.period_end].concept),
            "original_value":str(old[f.period_end].value)} if f.period_end in old else {}),
            "reason":"The imported revenue amount is not on the income statement; the verified total revenue row of that statement is used."}
           for f in adopted]
    return [*facts,*adopted],[*(d for d in diagnostics if d.get("name")!="revenue"),*notes]


def process(html,cik,facts,structured,filing_url,company_facts,existing=None):
    from s3_reconciliation import validate_facts
    existing=existing or []
    soup=BeautifulSoup(html,"html.parser")
    contexts=structured.read_contexts(soup,cik)
    original_verified,initial_rejected=validate_facts(html,cik,facts,structured,filing_url)
    original_by_key={(r.name,r.period_end):r for r in original_verified}
    verified=[]
    diagnostics=[];pending=[]
    for fact in facts:
        original=original_by_key.get((fact.name,fact.period_end))
        candidates=[]
        for row in existing:
            if (row.get("status")=="approved" and row.get("ticker")==fact.ticker and
                str(row.get("cik"))==str(cik) and row.get("accession")==fact.accession and
                row.get("metric")==fact.name and row.get("period_start")==fact.period_start and
                row.get("period_end")==fact.period_end and
                row.get("unit")==fact.unit and row.get("filing_url")==filing_url and
                row.get("reviewer") and row.get("review_reason") and row.get("reviewed_at")):
                candidates.append(row)
        if any(str(row.get("value"))!=str(fact.value) for row in candidates):
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,
                                "category":"multiple_candidate_conflict",
                                "reason":"Approved candidates disagree on the amount."})
            continue
        accepted=[original] if original else []
        for concept in dict.fromkeys(row["candidate_concept"] for row in candidates):
            candidate=replace(fact,concept=concept)
            good,_=validate_facts(html,cik,[candidate],structured,filing_url)
            accepted.extend(good)
        if not original and candidates and not accepted:
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":"data_unavailable",
                                "reason":"Approved candidate failed original-statement revalidation."})
        if not original and candidates and accepted:
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":"concept_mismatch",
                                "reason":"Original Concept failed; approved alternative revalidated."})
        if accepted:
            representations={(str(f.value),f.period_start,f.period_end,f.unit) for f in accepted}
            if len(representations)==1 and len({f.concept for f in accepted})==1:
                verified.append(accepted[0])
            else:
                diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":"multiple_candidate_conflict"})
            continue
        scope_issues=[r for r in initial_rejected if r.get("name")==fact.name and
                      r.get("period_end")==fact.period_end and r.get("category")=="accounting_scope_mismatch"]
        diagnostics.extend(scope_issues)
        found=set()
        validated={}
        for tag in soup.find_all("ix:nonfraction"):
            name=tag.get("name","")
            original=fact.concept if ":" in fact.concept else "us-gaap:"+fact.concept
            if not name or name.lower()==original.lower() or not tag.get("id"):
                continue
            if tag.get("scale","0") not in {"0","3","6","9"}:
                continue
            if contexts.get(tag.get("contextref"))!=(fact.period_start,fact.period_end):
                continue
            try:
                value=Decimal(structured.normalized(tag).replace(",",""))*(Decimal(10)**int(tag.get("scale","0")))
                if tag.get("sign")=="-":value=-value
            except (ValueError,InvalidOperation):continue
            if value!=Decimal(str(fact.value)):continue
            concept=name.split(":",1)[-1]
            if (name,tag["id"]) in found:continue
            found.add((name,tag["id"]))
            candidate=replace(fact,concept=name)
            good,_=validate_facts(html,cik,[candidate],structured,filing_url)
            for item in good:
                if not item.source_url.endswith("#"+tag["id"]):continue
                row=tag.find_parent("tr");label=structured.normalized(row.find(["td","th"])) if row else ""
                taxonomy=company_facts.get("facts",{}).get(name.split(":",1)[0],{}).get(concept,{})
                record={"candidate_id":key(fact,name,filing_url),"ticker":fact.ticker,"cik":cik,
                        "accession":fact.accession,"metric":fact.name,"original_concept":fact.concept,
                        "candidate_concept":name,"label":label,"period_start":fact.period_start,
                        "period_end":fact.period_end,"value":str(fact.value),"unit":fact.unit,
                        "scale":tag.get("scale","0"),"filing_url":filing_url,
                        "anchor":item.source_url,"status":"pending_approval",
                        "checks":{"entity":True,"accession":True,"period":True,"consolidated_scope":True,
                                  "dimensions":True,"statement_location":True,"unit":True,"scale":True,"normalized_value":True,
                                  "accounting_equivalence":"requires human review"},
                        "taxonomy":{"label":taxonomy.get("label"),"description":taxonomy.get("description")}}
                old=next((r for r in existing if r.get("candidate_id")==record["candidate_id"]),None)
                pending.append(old or record)
                validated[record["candidate_id"]]=item
        matches=[r for r in pending if r["metric"]==fact.name and r["period_end"]==fact.period_end]
        adopted=None if scope_issues else equivalent_substitution(
            fact,[(r,validated.get(r["candidate_id"])) for r in matches],company_facts)
        if adopted is not None:
            pending[:]=[r for r in pending if r not in matches]
            verified.append(adopted)
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,
                                "category":"equivalent_concept_substitution",
                                "original_concept":full_concept(fact.concept),"adopted_concept":adopted.concept,
                                "source_url":adopted.source_url,
                                "reason":"Original Concept is not tagged on the statement; a whitelisted synonym "
                                         "with the identical Company Facts value passed original-statement checks."})
            continue
        if not scope_issues:
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":"concept_mismatch",
                                "reason":"Original mapped fact failed statement verification."})
        if not matches:
            diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":"candidate_not_found",
                                "reason":"No equal-value candidate passed the target statement, period and unit checks."})
        if matches:
            category=("multiple_candidate_conflict" if len({r["candidate_concept"] for r in matches})>1
                      else "concept_mismatch")
        else:
            if scope_issues:
                continue
            original_name=fact.concept if ":" in fact.concept else "us-gaap:"+fact.concept
            tags=soup.find_all("ix:nonfraction",attrs={"name":original_name})
            same_period=[t for t in tags if contexts.get(t.get("contextref"))==(fact.period_start,fact.period_end)]
            usd_units={u.get("id") for u in soup.find_all("xbrli:unit")
                       if [structured.normalized(m).lower() for m in u.find_all("xbrli:measure")]==["iso4217:usd"]}
            if not tags:
                category="data_unavailable"
            elif not same_period:
                raw_period=[]
                for t in tags:
                    ctx=soup.find("xbrli:context",id=t.get("contextref"))
                    if ctx:
                        end=ctx.find("xbrli:enddate") or ctx.find("xbrli:instant")
                        start=ctx.find("xbrli:startdate")
                        if end and structured.normalized(end)==fact.period_end and (
                            structured.normalized(start) if start else None)==fact.period_start:
                            raw_period.append(ctx)
                category="scope_mismatch" if raw_period else "period_mismatch"
            elif not any(t.get("unitref") in usd_units for t in same_period):
                category="unit_mismatch"
            else:
                matching_value=False
                for tag in same_period:
                    if tag.get("unitref") not in usd_units or tag.get("scale","0") not in {"0","3","6","9"}:
                        continue
                    try:
                        amount=Decimal(structured.normalized(tag).replace(",",""))*(Decimal(10)**int(tag.get("scale","0")))
                        if tag.get("sign")=="-":amount=-amount
                        matching_value |= amount==Decimal(str(fact.value))
                    except (ValueError,InvalidOperation):
                        continue
                category="statement_location_mismatch" if matching_value else "amount_mismatch"
        if category=="concept_mismatch":
            diagnostics[-1]["candidate_ids"]=[r["candidate_id"] for r in matches]
            continue
        diagnostics.append({"name":fact.name,"period_end":fact.period_end,"category":category,
                            "reason":"Candidate facts require original-statement verification and accounting review.",
                            "candidate_ids":[r["candidate_id"] for r in matches]})
    return verified,diagnostics,pending
