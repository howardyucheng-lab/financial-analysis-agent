"""Run the Stage 6C S3 MVP on a fresh SEC filing; the existing S3 scripts remain rollback entry points."""
import argparse
import json
import os
import re
import sys
import time
from dataclasses import asdict, replace
from datetime import date
from s3_debt import DEBT_MAPPING, discover_labels, approved_labels, financing, structured_financing, calculate
from s3_scope import authorization_role, filing_scope_definitions, investigation_scope, ocf_direction
from fiscal_metadata import cover, numeric_cover_date, resolve, select_prior
from s3_reconciliation import reconciliation, validate_facts
from s3_concept_discovery import process as process_concept_candidates, approved_missing_facts, verified_revenue_fallback, statement_revenue
import sec_download
from s3_r1_mapping import INPUTS as SIX_R1_INPUTS, build as build_six_r1
from s3_delivery_report import generate as generate_report
from pathlib import Path
from types import SimpleNamespace
from textwrap import wrap
from urllib.error import HTTPError
from urllib.request import urlopen

import numpy as np
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import OpenAI
from s3_context_expansion import expand as expand_context
from s3_accounting_basis import basis_check, income_statement_basis
from s3_metric_alignment import SEMANTIC_REVIEW, governance as metric_governance, metric_check
from financial_analysis_agent.agent.evidence import EvidenceAnswer, check_citation_ids, deduplicate_ranked, rank_passages
from financial_analysis_agent.agent.experiments.s3_requirements import validate_and_register_requirements
from financial_analysis_agent.agent.experiments.s3_summary import build_final_summary
from financial_analysis_agent.agent.experiments.s3_question_selection import build_s3_question_selection
from financial_analysis_agent.ingestion.sec import SecCompanyFactsClient
from financial_analysis_agent.tools.signal_details import screen_with_details

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from run_investigation import EVIDENCE_PROMPT

# Production components formerly loaded by file path from experiment folders (s3_components/derive.py).
from s3_components import QUESTION_BANK
from s3_components import verified_rows as structured
from s3_components import numeric_assembly as adapter
from s3_components import routing_rules as router
from s3_components import evaluator_schema as span
from s3_components import semantic_review as semantic
from s3_components import statement_fallback
from s3_components import measure_check
from s3_components.final_rules import RULES as FINAL_RULES

FINAL=EVIDENCE_PROMPT+"\nA financial context entry with a metric ID is a verified Python calculation. Respect Python accounting compatibility restrictions. Preserve all unresolved requirements."+FINAL_RULES
MINI="gpt-5.4-mini-2026-03-17"
SOL="gpt-6.2-sol"
LUNA="gpt-6-luna"  # OpenAI offers no dated version of it, so its answers can change without a change here
USE_LUNA="S3_LUNA"
SECOND_REVIEW="S3_SECOND_REVIEW"
RETRIEVAL_F="S3_RETRIEVAL_F"
# BC-88: the question bank also accepts evidence about the inputs of net margin, and a revenue passage then became "management explained
# that net margin fell because revenue increased". With S3_SECOND_REVIEW=on this text is asked for instead (R2; paid check of 2026-12-27).
DIRECT_REQUIREMENT={"Q_NPM_001":"Identify management explanation that directly addresses why net margin changed. A passage that only reports or "
                    "explains net income, revenue or operating margin addresses a related measure and is insufficient."}
EMBED="text-embedding-3-small"

def switched_on(name):
    """Every switch is off unless its value is "on"."""
    return os.getenv(name,"").strip().lower()=="on"

def first_model(rec):
    """The model that assesses the passages first and writes the answer: Mini, or Luna with S3_LUNA=on (AI-391). Same prompts, schemas and
    limits. The saved records keep the key "mini" for this step; `first_model` is saved only when it was not Mini."""
    if not switched_on(USE_LUNA):
        return MINI
    rec["first_model"]=LUNA
    return LUNA


def dump(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False,default=str)+"\n",encoding="utf8")

def schema(n):
    slots=span.create_model("IndexedReviews",__config__=span.ConfigDict(extra="forbid"),
                            **{f"p{i}":(span.PassageReview,...) for i in range(1,n+1)})
    return span.create_model("BasisRecognition",__config__=span.ConfigDict(extra="forbid"),
        passages=(slots,...),requirement_evaluations=(list[span.RequirementEvaluation],...),links=(list[span.Link],...))

def invoke(model,effort,budget,output,prompt,payload,record):
    start=time.perf_counter()
    chat=ChatOpenAI(model=model,reasoning_effort=effort,max_tokens=budget,max_retries=0,timeout=90,use_responses_api=False)
    try:
        response=chat.with_structured_output(output,method="json_schema",strict=True,include_raw=True).invoke(
            [("system",prompt),("human",json.dumps(payload,ensure_ascii=False))])
        raw=response["raw"]
        record.update(raw=raw.content,metadata=raw.response_metadata,usage=raw.usage_metadata)
        if response["parsed"] is None:
            raise ValueError(str(response["parsing_error"]))
        json.loads(raw.content,object_pairs_hook=span.unique_object)
        return response["parsed"].model_dump()
    finally:
        record["seconds"]=time.perf_counter()-start

def fetch(args,out):
    import os
    contact=os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    if not contact:
        raise ValueError("SEC_USER_AGENT is required")
    filings=f"https://www.sec.gov/Archives/edgar/data/{args.cik}/{args.accession.replace('-','')}/{args.stem}.htm"
    stats={}
    sources={"html":filings,"json":f"https://data.sec.gov/api/xbrl/companyfacts/CIK{args.cik:010d}.json"}
    for ext,url in sources.items():
        start=time.perf_counter()
        item=stats[ext]={"url":url}
        try:
            status,data=sec_download.read(url,contact,urlopen,item)
            item.update(status=status,bytes=len(data))
            (out/f"{args.ticker}.{ext}").write_bytes(data)
        except (HTTPError,OSError) as error:
            item["error"]=str(error)
            if ext=="html" or (args.questions is None and isinstance(error,sec_download.DownloadFailed)):
                raise  # BC-96: the automatic selection needs both files, so say why at once
        finally:
            item["seconds"]=time.perf_counter()-start
            dump(out/"download.json",stats)
    return filings

def section_heading(node, text):
    """Return an observed heading level and label when the markup supports it."""
    if not text or node.find_parent("a") or node.find("a", href=True):
        return None
    if re.fullmatch(r"h[1-6]",node.name):
        return int(node.name[1]),text
    if len(text)>150 or re.fullmatch(r"\d+|Table of Contents",text,re.I):
        return None
    spans=[s for s in node.find_all(["span","b","strong"]) if s.get_text(strip=True)]
    if not spans or not all(s.name in {"b","strong"} or
                            re.search(r"font-weight:\s*(?:bold|[7-9]00)\b",s.get("style",""),re.I)
                            for s in spans):
        return None
    if re.match(r"^Item\s+\d+[A-Z]?\.",text,re.I):
        if re.match(r"^Item\s+7\.\s*Management.s Discussion and Analysis",text,re.I):
            return 1,"Item 7. MD&A"
        return 1,text
    if text.isupper() and re.search(r"[A-Z]{3}",text):
        return 2,text
    if len(text.split())<=12 and not text.endswith((".",":",";")):
        return 3,text
    return None

def toc_heading_paths(tree):
    """Use verified internal index links and indentation when a filing supplies them."""
    ids={node.get("id") for node in tree.find_all(attrs={"id":True})}
    occurrences={}
    def key(text):
        return " ".join(re.findall(r"\w+",text.casefold()))
    def indentation(cell):
        style=cell.get("style","")
        explicit=re.search(r"(?:^|;)\s*padding-left\s*:\s*([\d.]+)(pt|px)",style,re.I)
        if explicit:return float(explicit.group(1)),explicit.group(2).lower()
        shorthand=re.search(r"(?:^|;)\s*padding\s*:\s*([^;]+)",style,re.I)
        if not shorthand:return None
        values=re.findall(r"([\d.]+)(pt|px)",shorthand.group(1),re.I)
        if len(values) not in (1,2,3,4):return None
        value=values[3] if len(values)==4 else values[1] if len(values)>1 else values[0]
        return float(value[0]),value[1].lower()
    for table in tree.find_all("table"):
        rows=[];linked=0;units=set();depths=set()
        for tr in table.find_all("tr"):
            if tr.find_parent("table") is not table:continue
            cells=tr.find_all(["td","th"],recursive=False)
            if len(cells)<2:continue
            label=" ".join(cells[0].get_text(" ",strip=True).split())
            indent=indentation(cells[0])
            if not label or len(label)>150 or len(label.split())>12 or indent is None:continue
            link=tr.find("a",href=re.compile(r"^#"))
            target=link.get("href","")[1:] if link else ""
            valid=bool(link and target in ids and re.fullmatch(r"\d+",link.get_text(strip=True)))
            if link and not valid:continue
            rows.append((label,indent[0],target if valid else None));units.add(indent[1]);depths.add(indent[0]);linked+=int(valid)
        # Avoid treating ordinary numeric tables as a hierarchy index.
        if linked<5 or len(depths)<2 or len(units)!=1:continue
        stack=[]
        for label,indent,target in rows:
            while stack and stack[-1][0]>=indent:stack.pop()
            stack.append((indent,label))
            # Unlinked entries are retained only as observed parents, not matched headings.
            if target:
                occurrences.setdefault(target,set()).add((key(label),tuple(x[1] for x in stack)))
    return {target:next(iter(entries)) for target,entries in occurrences.items() if len(entries)==1}

def indexed_heading_path(node,text,toc_paths):
    """Require the source's actual nearby target anchor, not just a repeated title."""
    label=" ".join(re.findall(r"\w+",text.casefold()))
    for candidate in [node,*node.find_all(attrs={"id":True})]:
        entry=toc_paths.get(candidate.get("id"))
        if entry and entry[0]==label:return list(entry[1])
    for candidate in node.find_all_previous(limit=20):
        entry=toc_paths.get(candidate.get("id"))
        if entry and entry[0]==label:return list(entry[1])
        # An earlier identical heading owns its anchor; do not reuse it.
        if (candidate.name in {"p","div","h1","h2","h3","h4","h5","h6"}
                and not candidate.find(["p","div","table"])
                and " ".join(re.findall(r"\w+",candidate.get_text().casefold()))==label):
            return None
    return None

def italic_heading(node):
    spans=[s for s in node.find_all(["span","b","strong","i","em"]) if s.get_text(strip=True)]
    return bool(spans) and all(s.name in {"i","em"} or re.search(r"font-style\s*:\s*italic",s.get("style",""),re.I) for s in spans)


def paragraphs(html,filing):
    tree=BeautifulSoup(html,"html.parser")
    out=[]
    headings={}
    toc_paths=toc_heading_paths(tree)
    active_toc_depth=None
    for node in tree.find_all(["p","div","h1","h2","h3","h4","h5","h6"]):
        if node.find_parent(["table","ix:header","ix:hidden","script","style"]) or node.find(["p","div","table"]):
            continue
        text=" ".join(node.get_text().split())
        heading=section_heading(node,text)
        if heading:
            level,label=heading
            toc_path=indexed_heading_path(node,text,toc_paths)
            if level==1:
                headings={1:label}
                active_toc_depth=None
            elif toc_path and 1 in headings:
                headings={1:headings[1]}
                for index,part in enumerate(toc_path,2):headings[index]=part
                active_toc_depth=max(headings)
            else:
                # A reliably italic, non-index heading may be a child of the current indexed section.
                if active_toc_depth is not None and level==3 and italic_heading(node):
                    level=active_toc_depth+1
                else:
                    active_toc_depth=None
                headings={k:v for k,v in headings.items() if k<level}
                headings[level]=label
        if node.name not in {"p","div"}:
            continue
        for part in wrap(text,1800,break_on_hyphens=False) if len(text.split())>=7 else []:
            out.append({"id":f"{filing['accession']}-live-p{len(out)+1:04d}","text":part,**filing,
                        "section_path":list(headings.values())})
    return out

def embed(client,texts,record):
    start=time.perf_counter()
    vectors=[]
    record.update(calls=0,tokens=0)
    for i in range(0,len(texts),128):
        response=client.embeddings.create(model=EMBED,input=texts[i:i+128])
        record["calls"]+=1
        record["tokens"]+=response.usage.total_tokens
        vectors.extend(r.embedding for r in sorted(response.data,key=lambda d:d.index))
    record["seconds"]=time.perf_counter()-start
    return np.asarray(vectors,dtype=np.float32)

def cause_links(result,links,n):
    if result["status"] not in {"supported","partial"}:
        return []
    if len(set(result["evidence_indices"]))!=len(result["evidence_indices"]) or any(not 1<=i<=n for i in result["evidence_indices"]):
        raise ValueError("Invalid Mini citation indices")
    accepted=[]
    for l in links:
        i=l["evidence_index"]
        if i in result["evidence_indices"] and l["role"] in {"direct","partial"}:
            p=result["passages"][f"p{i}"]
            if p["relevance"]=="highly_relevant":
                accepted.append({"index":i,"quote":l["source_quote"],"support":l["role"],
                                 "reason":p["reason"],"limitation":l["limitation"] or p["limitation"]})
    return accepted

def prior_only_disclosure(text, fiscal_metadata):
    prior=fiscal_metadata["prior"]
    target=fiscal_metadata["target"]
    if prior.get("status")!="verified" or target.get("status")!="verified":
        return False
    def mentions(period):
        year=period["fiscal_year"]
        return bool(re.search(rf"\b(?:FY\s*|fiscal(?:\s+year)?\s+|(?:in|during|ended|for)\s+){year}\b",
                              text,re.I) or period["period_end"] in text)
    return mentions(prior) and not mentions(target)


def names_even_earlier_year(text, fiscal_metadata):
    """BC-87: by plain year numbers, no phrases. A year before the prior year is named and the target year is not."""
    years={int(y) for y in re.findall(r"\b(20[0-4]\d)\b",text)}
    return fiscal_metadata["target"]["fiscal_year"] not in years and any(y<fiscal_metadata["prior"]["fiscal_year"] for y in years)


def excluded_for_year(link,ctx):
    """A quote that names the prior year but not the target year is excluded. BC-87: "increased 3% over fiscal 2024" is such a quote
    and is about fiscal 2025. Which year a sentence is about is for Sol to say, once its input states both years (question_sol);
    Python then excludes only an explicit conflict. Without that answer the quote stays excluded."""
    fiscal_metadata=ctx.args.fiscal_metadata
    if not prior_only_disclosure(link["quote"],fiscal_metadata):
        return False
    told="comparison_period" in (ctx.rec.get("sol_input") or {}) and link.get("period_matches") is True
    if told or getattr(ctx,"before_second_review",False):
        return names_even_earlier_year(link["quote"],fiscal_metadata)
    return True


def question_context(qid,question,company,docs,vectors,client,args,rec):
    return SimpleNamespace(qid=qid,question=question,company=company,docs=docs,vectors=vectors,
                           client=client,args=args,rec=rec,failed_evaluation=False)


def question_r1(ctx):
    qid=ctx.qid
    question=ctx.question
    company=ctx.company
    args=ctx.args
    rec=ctx.rec
    scope_definitions=company.get("financial_scope_definitions",{})
    target_scope=investigation_scope(question,scope_definitions)
    rec["target_financial_scope"]=target_scope
    ctx.scope_definitions=scope_definitions
    ctx.target_scope=target_scope
    if qid == "Q_OCF_003":
        return
    reqs=question.get("required_evidence") or [
        {"requirement_id":"R1","description":"Verify the financial inputs needed for this question."},
        {"requirement_id":"R2","description":question["question"]}]
    if switched_on(SECOND_REVIEW) and qid in DIRECT_REQUIREMENT:
        reqs=[{**r,"description":DIRECT_REQUIREMENT[qid]} if r["requirement_id"]=="R2" else r for r in reqs]
    r2,=[r for r in reqs if r["requirement_id"]=="R2"]
    start=time.perf_counter()
    mapped=None
    has_mapping=qid in company["requirements"] or qid in SIX_R1_INPUTS or qid=="Q_DEBT_001"
    if qid=="Q_DEBT_001":
        mapped=calculate(company.get("validated_facts",[]),[args.prior,args.current],company.get("debt_financing",[]))
        rows=[]
        r1_gaps=[] if mapped["status"]=="verified" else [mapped["reason"]]
        r1_status="Pass" if not r1_gaps else "Unresolved"
        derived=None
    elif qid in SIX_R1_INPUTS:
        mapped=build_six_r1(qid,company.get("validated_facts",[]),[args.prior,args.current])
        rows=[]
        r1_gaps=[] if mapped["status"]=="verified" else [mapped["reason"]]
        r1_status="Pass" if mapped["status"]=="verified" else "Unresolved"
        derived=None
    elif qid in company["requirements"]:
        rows,r1_gaps=adapter.adapt(company,qid)
        r1_status=company["requirements"][qid]["R1"]["status"]
        derived=company["requirements"][qid]["R1"]["derived_margin"]
    else:
        rows=[]
        r1_gaps=["Verified financial inputs for this question are not yet mapped."]
        r1_status="Unresolved"
        derived=None
    numeric=({"items":mapped["metrics"]} if mapped is not None else
             adapter.numeric_summary(rows,[r["evidence_id"] for r in rows],r1_gaps,derived))
    if target_scope!="consolidated":
        rec["out_of_scope_financial_metrics"]=numeric["items"]
        numeric={"items":[]}
        if mapped is not None:
            mapped={**mapped,"evidence":[],"reconciliation":None}
        rows=[]
        r1_status="Unresolved"
        r1_gaps=["Verified financial values for the requested scope are unavailable."]
    rec["r1_seconds"]=time.perf_counter()-start
    ctx.reqs=reqs
    ctx.r2=r2
    ctx.mapped=mapped
    ctx.has_mapping=has_mapping
    ctx.rows=rows
    ctx.r1_gaps=r1_gaps
    ctx.r1_status=r1_status
    ctx.numeric=numeric


def question_objective_reconciliation(ctx):
    company=ctx.company
    rec=ctx.rec
    reqs=[
        {"requirement_id":"R1","description":"Verify consolidated net income, reconciliation rows and operating cash flow for the reporting period."},
        {"requirement_id":"R2","description":"Identify the original statement's reconciliation items and reconcile them to operating cash flow."}]
    data=company["cash_flow_reconciliation"]
    rows=data.get("rows",[]) if data["status"]=="verified" else []
    sources=[{"id":r["evidence_id"],"text":r["label"]+": "+r["value"]+" USD",
              "source_url":r["source_url"]} for r in rows]
    evaluations=[{"requirement_id":q["requirement_id"],"status":"supported" if rows else "not_evaluated",
                  "evidence_ids":[r["evidence_id"] for r in rows],
                  "reason":data["reason"]} for q in reqs]
    registry=validate_and_register_requirements(reqs,evaluations,{r["id"] for r in sources})
    for item in registry["unconfirmed"]:
        item["category"]="data_unavailable"
    metrics=[{"kind":"financial_metric","metric_id":r["evidence_id"],"label":r["label"],
              "value":r["value"],"unit":r["unit"],"period":r["period_end"],"period_start":r["period_start"],
              "accounting_basis":"consolidated cash flow reconciliation","evidence_ids":[r["evidence_id"]],
              "source_urls":[r["source_url"]]} for r in rows]
    rec.update(registry=registry,financial_metrics=metrics,evidence=sources,claims=[],
               information_gaps=registry["unconfirmed"],reconciliation=data)


def without_headings(ranked,top_k):
    """The first top_k passages that are not just the heading of their own section, and the headings ranked before the last of them."""
    plain=lambda s:" ".join(s.split()).strip(" .:").casefold()
    kept,headings=[],[]
    for row in ranked:
        if len(kept)==top_k:
            break
        path=row["passage"].get("section_path") or []
        if path and plain(row["passage"]["text"])==plain(path[-1]):
            headings.append(row["passage"]["id"])
        else:
            kept.append(row)
    return kept,headings


def question_retrieval(ctx):
    args=ctx.args
    question=ctx.question
    docs=ctx.docs
    vectors=ctx.vectors
    client=ctx.client
    rows=ctx.rows
    rec=ctx.rec
    fy_info=args.fiscal_metadata["target"]
    query_text=question["question"]
    if fy_info["status"] == "verified":
        query_text += f" FY{fy_info['fiscal_year']}"
    retrieval_f=switched_on(RETRIEVAL_F)  # the configuration selected in v1.2-retrieval-granularity/
    prior_info=args.fiscal_metadata["prior"]
    if prior_info["status"] == "verified" and not retrieval_f:
        query_text += f" FY{prior_info['fiscal_year']}"
    if not retrieval_f:
        query_text += f" periods ending {args.current} and {args.prior}"
    rec["retrieval_query"]=query_text
    rec["fiscal_metadata"]=args.fiscal_metadata
    query=embed(client,[query_text],rec.setdefault("query_embedding",{}))[0]
    start=time.perf_counter()
    ranked=deduplicate_ranked(rank_passages(docs,vectors,query,top_k=len(docs)),top_k=len(docs) if retrieval_f else 15)
    if retrieval_f:
        ranked,headings=without_headings(ranked,15)
        rec["retrieval_f"]={"headings_left_out":headings}
    candidates=[r["passage"] for r in ranked]
    candidates,expansion=expand_context(candidates,docs)
    if expansion:
        rec["context_expansion"]=expansion
    rec.update(retrieval_seconds=time.perf_counter()-start,candidates=candidates,structured_rows=rows)
    ctx.candidates=candidates


def context_note(passage,candidates):
    """Tell the models which lead-in an expanded passage follows; it is not evidence of causation."""
    if passage.get("retrieval_method")!="context_expansion":
        return {}
    trigger=next(i for i,c in enumerate(candidates,1) if c["id"]==passage["trigger_passage_id"])
    return {"context":f"Added because it follows passage {trigger} in the same section of the filing, "
                       f"after a lead-in ending 'the following:' (document order {passage['document_order']}). "
                       "Judge it only on its own text; this placement does not establish what it explains."}


def question_review_setup(ctx):
    r2=ctx.r2
    qid=ctx.qid
    rows=ctx.rows
    r1_status=ctx.r1_status
    question=ctx.question
    candidates=ctx.candidates
    rec=ctx.rec
    descriptions=r2["description"]
    links=[]; causes={}; reason=descriptions
    status="unresolved"
    if qid in {"Q_CA_001","Q_CL_001"} and rows and r1_status=="Pass":
        status="supported"
        reason="Original consolidated balance-sheet rows and reporting date verified."
    elif qid not in {"Q_CA_001","Q_CL_001"}:
        inputs={"question":question["question"],"required_evidence":[r2],"passages":[
            {"index":i,"section":s.get("section",""),"text":s["text"],"section_path":s.get("section_path",[]),
             **context_note(s,candidates)}
            for i,s in enumerate(candidates,1)]}
        rec["mini_input"]=inputs
        ctx.inputs=inputs
    ctx.descriptions=descriptions
    ctx.status=status
    ctx.reason=reason
    ctx.links=links
    ctx.causes=causes


def question_mini(ctx):
    candidates=ctx.candidates
    inputs=ctx.inputs
    rec=ctx.rec
    descriptions=ctx.descriptions
    mini=invoke(first_model(rec),"none",2600,schema(len(candidates)),span.PROMPT,inputs,rec.setdefault("mini",{}))
    rec["mini"]["parsed"]=mini
    m,=[r for r in mini["requirement_evaluations"] if r["requirement_id"]=="R2"]
    status=m["status"]; reason=m["reason"]
    filtered=[l for l in mini["links"] if l["requirement_id"]=="R2"]
    rec["routing"]=router.flags(descriptions,m,filtered)
    links=cause_links({**m,"passages":mini["passages"]},filtered,len(candidates))
    risk=semantic_risk(ctx,links)  # B1: routes the question to Sol; never authorizes by itself
    if risk:  # recorded only when present, so records without a risk keep their earlier shape
        rec["semantic_risk"]=risk
    ctx.m=m
    ctx.status=status
    ctx.reason=reason
    ctx.links=links
    waiting=awaiting_second_review(ctx)  # BC-83: also routes the question to Sol
    if waiting:
        rec["second_review"]={"trigger":"first_review_only","passages":waiting}


def awaiting_second_review(ctx):
    """BC-83: passages the rules below would authorize on Mini's word alone. Mini's role means relevance, not that a reason is
    stated, so with S3_SECOND_REVIEW=on (default off) Sol reviews them first. What the rules reject anyway is not sent to Sol."""
    flags=ctx.rec["routing"]
    if not switched_on(SECOND_REVIEW) or flags["T2"] or flags["T3"] or ctx.rec.get("semantic_risk"):
        return []  # off, or Sol reviews this question anyway
    # question_authorization itself, on a copy; nothing is kept. BC-87: a quote whose year only Sol can judge is sent to Sol as well.
    # With S3_MEASURE_CHECK=on so is a passage refused only because its scope is not confirmed: Sol names the measure (BC-60).
    trial=SimpleNamespace(**{**vars(ctx),"rec":{},"causes":{},"before_second_review":True})
    question_authorization(trial)
    return list(trial.causes)


def semantic_risk(ctx,links):
    """B1: Mini-proposed passages whose metric (F3) or net income basis (F1) Python cannot resolve."""
    governed=metric_governance(ctx.docs)
    statement=ctx.company.get("income_statement_basis") or {"status":"unknown"}
    risks=[]
    for l in links:
        source=ctx.candidates[l["index"]-1]
        if metric_check("partial",ctx.qid,source["id"],l["quote"],governed)[1]==SEMANTIC_REVIEW:
            risks.append({"id":source["id"],"trigger":"F3_metric"})
        if ("net_income" in SIX_R1_INPUTS.get(ctx.qid,()) and
                basis_check("partial",l["quote"],source.get("section_path",[]),statement)[1]==SEMANTIC_REVIEW):
            risks.append({"id":source["id"],"trigger":"F1_basis"})
    return risks


def named_measure(role,reason,link,source,ctx):
    """BC-60/75/84/90, S3_MEASURE_CHECK=on (default off): the measure Sol names for the stated reason must be the one the question asks for.
    Returns (role, reason, record)."""
    if getattr(ctx,"before_second_review",False):  # trial run: which passages does Sol have to look at?
        scope=ctx.company["measure_scope"]
        waiting=role is None and reason=="unconfirmed_financial_scope" and not measure_check.about_one_part(source,scope)
        return (link["support"] if waiting else role),reason,None
    parent=no_minority=False
    if measure_check.ASKED[ctx.qid]=="net income":
        statement=ctx.company.get("income_statement_basis") or {"status":"unknown"}
        no_minority=statement.get("status")=="no_nci"
        check=basis_check("partial",link["quote"],source.get("section_path",[]),statement)[2]
        # The quote itself must name the parent's net income. If it also says "net income" without a basis (F1), Sol must name the parent's.
        parent=bool(check) and "parent" in check["evidence_basis"] and (check["result"]=="aligned" or
            check["result"]==SEMANTIC_REVIEW and measure_check.names_the_parent(link.get("basis")))
    return measure_check.decide(ctx.qid,link,source,ctx.target_scope,role,reason,ctx.company["measure_scope"],parent,no_minority)


def semantic_gate(role,link,ctx,check,same_measure=None):
    """B1: restore the role held before a semantic-risk check only on Sol's own confirming claim; otherwise reject.
    Deterministic vetoes run separately and can still remove the role afterwards.
    BC-90: with S3_MEASURE_CHECK=on `same_measure` replaces the comparison of two free texts of the model."""
    sol=(ctx.rec.get("sol") or {}).get("parsed")
    same=link.get("basis")==(sol or {}).get("target_basis") if same_measure is None else same_measure
    confirmed=bool(sol) and "basis" in link and link.get("support") in {"direct","partial"} and \
        link.get("period_matches") is True and same and link["basis"]!="unknown"
    check["semantic_review"]={"reviewer":"sol" if sol else None,"confirmed":confirmed,
        "sol_support":link.get("support") if sol else None,"sol_basis":link.get("basis") if sol else None,
        "sol_target_basis":sol.get("target_basis") if sol else None}
    check["result"]="sol_confirmed" if confirmed else "semantic_review_unconfirmed"
    return (role,None) if confirmed else (None,"semantic_review_unconfirmed")


def question_sol(ctx):
    descriptions=ctx.descriptions
    inputs=ctx.inputs
    m=ctx.m
    rec=ctx.rec
    payload={"requirement":descriptions,"passages":inputs["passages"],"mini":m}
    if measure_check.switched_on():  # BC-84: ask Sol to name the measure that the stated reason explains
        payload["requirement"]=measure_check.requirement(ctx.qid,descriptions)
    if switched_on(SECOND_REVIEW):  # BC-87: tell Sol which years are compared, so that period_matches can mean something
        periods={k:ctx.args.fiscal_metadata[k] for k in ("target","prior")}
        if all(p.get("status")=="verified" for p in periods.values()):
            payload["comparison_period"]={k:{"fiscal_year":p["fiscal_year"],"period_end":p["period_end"]} for k,p in periods.items()}
    rec["sol_input"]=payload
    sol=invoke(SOL,"medium",5200,semantic.Review,semantic.prompt,payload,rec.setdefault("sol",{}))
    rec["sol"]["parsed"]=sol
    status,reason=sol["status"],sol["reason"]
    links=[{**l,"limitation":"Scope: "+l["basis"]} for l in sol["claims"] if l["period_matches"]]
    ctx.status=status
    ctx.reason=reason
    ctx.links=links


def question_authorization(ctx):
    status=ctx.status
    links=ctx.links
    candidates=ctx.candidates
    scope_definitions=ctx.scope_definitions
    target_scope=ctx.target_scope
    qid=ctx.qid
    rec=ctx.rec
    causes=ctx.causes
    reason=ctx.reason
    status,allowed=router.objective(status,links,candidates)
    excluded=[]
    scope_review=[]
    governed=metric_governance(ctx.docs)  # BC-62: lead-in governance from document structure, not retrieval route
    for l in allowed:
        source=candidates[l["index"]-1]
        if excluded_for_year(l,ctx):
            excluded.append(source["id"])
            continue
        role,scope_reason=authorization_role(source,l,target_scope,scope_definitions,
            regional_revenue=qid=="Q_REV_001")
        named=same_measure=None
        if measure_check.applies(qid):
            role,scope_reason,named=named_measure(role,scope_reason,l,source,ctx)
            same_measure=bool(named) and named["result"]==measure_check.MATCH
        # BC-62: veto only; a governed passage must explain the question's financial metric.
        before=role
        role,metric_reason,metric=metric_check(role,qid,source["id"],l["quote"],governed)
        if metric_reason==SEMANTIC_REVIEW:  # B1/F3
            role,metric_reason=semantic_gate(before,l,ctx,metric,same_measure)
        scope_reason=metric_reason or scope_reason
        basis=None
        if "net_income" in SIX_R1_INPUTS.get(qid,()):
            # BC-61: veto only; never raises support or re-authorizes rejected evidence.
            before=role
            role,basis_reason,basis=basis_check(role,l["quote"],source.get("section_path",[]),
                ctx.company.get("income_statement_basis") or {"status":"unknown"})
            if basis_reason==SEMANTIC_REVIEW:  # B1/F1
                role,basis_reason=semantic_gate(before,l,ctx,basis,same_measure)
            scope_reason=basis_reason or scope_reason
        scope_review.append({"id":source["id"],"role":role,"reason":scope_reason,
            "quote":l["quote"],"section_path":source.get("section_path",[]),"source_url":source["source_url"],
            **({"financial_metric_check":metric} if metric else {}),
            **({"accounting_basis_check":basis} if basis else {}),
            **({"named_measure_check":named} if named else {})})
        if role:
            approved={**l,"support":role,"financial_scope_check":scope_reason}
            causes.setdefault(source["id"],{"source_url":source["source_url"],"spans":[]})["spans"].append(approved)
    rec["scope_authorization"]=scope_review
    if qid=="Q_OCF_001":
        directions={ocf_direction(x["quote"]) for x in scope_review if x["role"]}
        if {1,-1} <= directions and not (measure_check.applies(qid) and getattr(ctx,"before_second_review",False)):  # Sol decides first
            causes.clear()
            for item in scope_review:
                if item["role"]:
                    item.update(role=None,reason="conflicting_ocf_direction")
    if excluded:
        rec["prior_period_excluded_evidence"]=excluded
        status="partial" if causes else "unresolved"
        reason="Prior-period-only disclosures were excluded from this requirement."
    if scope_review and not causes:
        status="unresolved"
    elif causes and not any(x["role"]=="direct" for x in scope_review):
        status="partial"
    if any(x["role"]!= "direct" for x in scope_review) and causes:
        reason="Only evidence within its verified financial scope is authorized."
    ctx.status=status
    ctx.reason=reason
    ctx.causes=causes


def question_registry(ctx):
    has_mapping=ctx.has_mapping
    causes=ctx.causes
    status=ctx.status
    reason=ctx.reason
    rec=ctx.rec
    mapped=ctx.mapped
    rows=ctx.rows
    r1_status=ctx.r1_status
    qid=ctx.qid
    descriptions=ctx.descriptions
    r1_gaps=ctx.r1_gaps
    if not has_mapping and causes:
        rec["candidate_evidence_pending_review"]=causes
        causes={}
        status="unresolved"
        reason="This question's verified financial inputs and evidence requirements are not yet mapped."
    r1_ids=[r["id"] for r in mapped["evidence"]] if mapped is not None else [r["evidence_id"] for r in rows]
    numerical_sources=(mapped["evidence"] if mapped is not None else
        [{"id":r["evidence_id"],"source_url":r["source_url"],"text":r["label"]+" | "+
          " | ".join(f"{d}: {v['usd']} USD" for d,v in r["values"].items())} for r in rows])
    r2_ids=r1_ids if status=="supported" and qid in {"Q_CA_001","Q_CL_001"} else list(causes)
    body=[{"id":eid,"source_url":item["source_url"],"text":"\n".join(s["quote"] for s in item["spans"]),
           "authorized_scope":item["spans"]} for eid,item in causes.items()]
    evidence=numerical_sources+body
    if "evaluation_error" in rec:
        gap_reason = "The evidence evaluation failed; the requirement remains unconfirmed. " + descriptions
    elif any(x["role"] is None for x in rec.get("scope_authorization",[])):
        gap_reason = "No retrieved disclosure could be confirmed for the requested financial scope. " + descriptions
    else:
        gap_reason = "The evidence retrieved so far is insufficient to confirm this requirement. " + descriptions
    if status == "partial":
        reason = reason + " The evidence retrieved so far is insufficient to fully confirm this requirement."
    evaluations=[
      {"requirement_id":"R1","status":"supported" if r1_status=="Pass" else "partial" if r1_ids else "unsupported",
       "evidence_ids":r1_ids,"reason":"; ".join(r1_gaps) or "Verified original financial rows."},
      {"requirement_id":"R2","status":status if status in {"supported","partial"} else "unsupported",
       "evidence_ids":r2_ids,"reason":reason if status in {"supported","partial"} else gap_reason}]
    ctx.causes=causes
    ctx.status=status
    ctx.r1_ids=r1_ids
    ctx.evidence=evidence
    ctx.evaluations=evaluations


def question_reconciliation(ctx):
    reqs=ctx.reqs
    qid=ctx.qid
    mapped=ctx.mapped
    evidence=ctx.evidence
    rec=ctx.rec
    evaluations=ctx.evaluations
    r1_ids=ctx.r1_ids
    for req in reqs:
        if qid=="Q_DEBT_001" and req["requirement_id"]=="R3":
            bridge=mapped.get("reconciliation")
            if bridge:
                evidence.extend(bridge["evidence"])
                rec["debt_reconciliation"]=bridge
            evaluations.append({"requirement_id":"R3","status":"partial" if bridge else "unsupported",
                                "evidence_ids":r1_ids+[x["id"] for x in bridge["evidence"]] if bridge else [],
                                "reason":bridge["reason"] if bridge else "Verified carrying balances or same-scope financing evidence are unavailable."})
        elif req["requirement_id"] not in {"R1","R2"}:
            evaluations.append({"requirement_id":req["requirement_id"],"status":"not_evaluated",
                                "evidence_ids":[],"reason":"This requirement is not yet implemented."})


def question_registry_finalize(ctx):
    reqs=ctx.reqs
    evaluations=ctx.evaluations
    evidence=ctx.evidence
    qid=ctx.qid
    mapped=ctx.mapped
    r1_status=ctx.r1_status
    has_mapping=ctx.has_mapping
    rec=ctx.rec
    numeric=ctx.numeric
    registry=validate_and_register_requirements(reqs,evaluations,{x["id"] for x in evidence})
    for item in registry["unconfirmed"]:
        rid=item["requirement_id"]
        if qid=="Q_DEBT_001" and rid=="R3":
            item["category"]="evidence_insufficient" if mapped.get("reconciliation") or r1_status=="Pass" else "data_unavailable"
        elif rid not in {"R1","R2"} or (rid=="R1" and not has_mapping):
            item["category"]="not_implemented"
        elif "evaluation_error" in rec:
            item["category"]="evaluation_error"
        elif not has_mapping:
            item["category"]="not_implemented"
        elif rid=="R1":
            item["category"]="data_unavailable"
        else:
            item["category"]="evidence_insufficient"
    rec.update(registry=registry,financial_metrics=numeric["items"],evidence=evidence,claims=[])
    rec["information_gaps"]=registry["unconfirmed"]
    ctx.registry=registry


def question_final(ctx):
    args=ctx.args
    question=ctx.question
    numeric=ctx.numeric
    evidence=ctx.evidence
    registry=ctx.registry
    r1_ids=ctx.r1_ids
    status=ctx.status
    causes=ctx.causes
    rec=ctx.rec
    timing=args.fiscal_metadata
    payload={"question":question["question"],"financial_context":numeric["items"],"evidence":evidence,
             "comparison_period":timing,"question_sufficiency":registry,
             "evidence_authorization":{"R1":r1_ids,"R2":{"state":status,"spans":causes,
               "scope_rule":"Summarize saved assessment only; never extend a cited span beyond its recorded reason, scope, or limitation."}}}
    rec["final_input"]=payload
    output=invoke(first_model(rec),"none",2600,EvidenceAnswer,FINAL,payload,rec.setdefault("final",{}))
    parsed=EvidenceAnswer.model_validate(output)
    metrics={m["metric_id"]:m["evidence_ids"] for m in numeric["items"]}
    for claim in parsed.claims:
        claim.evidence_ids=list(dict.fromkeys(x for i in claim.evidence_ids for x in metrics.get(i,[i])))
    check_citation_ids(parsed,evidence)
    rec["claims"]=parsed.model_dump()["claims"]
    rec["open_questions"]=parsed.open_questions



def question_evaluation(stage, ctx):
    try:
        stage(ctx)
    except Exception as err:
        ctx.rec["evaluation_error"]=f"{type(err).__name__}: {str(err)[:250]}"
        ctx.status="unresolved"
        ctx.causes={}
        ctx.failed_evaluation=True


def run_question(qid,question,company,docs,vectors,client,args,rec):
    from s3_workflow.routing import objective_reconciliation, review_route, needs_sol, needs_final
    ctx=question_context(qid,question,company,docs,vectors,client,args,rec)
    question_r1(ctx)
    if objective_reconciliation(ctx):
        question_objective_reconciliation(ctx)
        return
    question_retrieval(ctx)
    question_review_setup(ctx)
    if review_route(ctx)=="mini":
        question_evaluation(question_mini,ctx)
        if needs_sol(ctx):
            question_evaluation(question_sol,ctx)
        if not ctx.failed_evaluation:
            question_evaluation(question_authorization,ctx)
    question_registry(ctx)
    question_reconciliation(ctx)
    question_registry_finalize(ctx)
    if needs_final(ctx):
        question_final(ctx)


def parse_arguments(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("ticker","accession","stem","filed","current","prior"):
        parser.add_argument("--"+key,required=True)
    parser.add_argument("--cik",type=int,required=True)
    for key in ("fy","prior-fy"):
        parser.add_argument("--"+key,type=int)
    parser.add_argument("--questions",nargs="+",choices=sorted(set(structured.QUESTIONS)|set(SIX_R1_INPUTS)|{"Q_DEBT_001"}))
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--concept-mappings",type=Path,help="Reviewed mapping records scoped to their filing and period")
    args=parser.parse_args(argv)
    if not (re.fullmatch("[A-Z0-9.-]+",args.ticker) and args.ticker not in {".",".."} and
            re.fullmatch("[0-9]{10}-[0-9]{2}-[0-9]{6}",args.accession) and re.fullmatch("[a-z0-9-]+",args.stem)):
        parser.error("Invalid SEC identifiers")
    if not date.fromisoformat(args.prior)<date.fromisoformat(args.current)<=date.fromisoformat(args.filed):
        parser.error("Invalid reporting periods")
    return args


def company_context(args):
    return SimpleNamespace(args=args, out=args.output)


def company_acquisition(ctx):
    args=ctx.args
    load_dotenv(ROOT/".env")
    out=args.output
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"settings.json",vars(args))
    fetch(args,out)
    ctx.start=time.perf_counter()
    ctx.out=out


@statement_fallback.applied(structured)  # Layer 1, off unless S3_STATEMENT_FALLBACK=on
def company_validation(ctx):
    args=ctx.args
    out=ctx.out
    spec=(args.cik,args.accession,args.stem,args.filed,args.current,args.prior)
    with numeric_cover_date(structured):  # BC-66
        company=structured.run_company(out,args.ticker,spec)
    company["requirements"]=structured.evaluate(company)
    company["income_statement_basis"]=income_statement_basis(  # BC-61; read first so BC-57 can use it
        BeautifulSoup((out/f"{args.ticker}.html").read_bytes(),"html.parser"),args.cik,[args.prior,args.current],structured)
    company["cash_flow_reconciliation"]=reconciliation((out/f"{args.ticker}.html").read_bytes(),
        company["filing"],args.current,args.cik,structured,income_basis=company["income_statement_basis"])
    import os
    current_url=company["filing"]["source_url"]
    try:
        current_meta=cover((out/f"{args.ticker}.html").read_bytes(),current_url)
    except ValueError as error:
        current_meta=None
        current_issue=str(error)
    previous=None
    prior_issue=None
    try:
        agent=os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
        submissions=json.loads(sec_download.read(f"https://data.sec.gov/submissions/CIK{args.cik:010d}.json",agent,urlopen)[1])
        if int(submissions["cik"]) != args.cik:
            raise ValueError("SEC submissions CIK mismatch")
        candidates=select_prior(submissions,args.prior,args.filed)
        if not candidates:
            raise ValueError("No previous annual filing in SEC recent submissions")
        candidate=candidates[0]
        prior_url=f"https://www.sec.gov/Archives/edgar/data/{args.cik}/{candidate['accessionNumber'].replace('-','')}/{candidate['primaryDocument']}"
        prior_html=sec_download.read(prior_url,agent,urlopen)[1]
        previous=cover(prior_html,prior_url)
        (out/f"{args.ticker}-prior-10k.html").write_bytes(prior_html)
    except (ValueError, OSError, KeyError) as error:
        prior_issue=str(error)
    args.fiscal_metadata=resolve(current_meta,previous,args.current,args.prior,args.fy,args.prior_fy)
    args.fiscal_metadata["target"]["issue"]=None if current_meta else current_issue
    args.fiscal_metadata["prior"]["issue"]=prior_issue
    for row in company["rows"]:
        if row["status"] == "Verified":
            for end, fact in row["values"].items():
                for label in ("target","prior"):
                    if end == args.fiscal_metadata[label]["period_end"]:
                        starts=args.fiscal_metadata[label].setdefault("verified_period_starts",[])
                        if fact["period_start"] and fact["period_start"] not in starts:
                            starts.append(fact["period_start"])
    dump(out/"fiscal-metadata.json",args.fiscal_metadata)
    dump(out/"structured.json",company)
    ctx.company=company
    automatic=args.questions is None
    ctx.automatic=automatic
    ctx.should_screen=automatic or any(q in SIX_R1_INPUTS or q=="Q_DEBT_001" for q in args.questions)
    if ctx.should_screen:
        years=(int(args.prior[:4]),int(args.current[:4]))
        if years[0] >= years[1]:
            raise ValueError("Screening requires distinct period-end calendar years")
        facts_path=out/f"{args.ticker}.json"
        if not facts_path.exists():
            raise ValueError("Company Facts unavailable for signal screening")
        facts_data=json.loads(facts_path.read_text(encoding="utf8"))
        listings={"0":{"ticker":args.ticker,"cik_str":args.cik,"title":facts_data.get("entityName",args.ticker)}}
        client_facts=SecCompanyFactsClient(user_agent=agent,
            fetch_json=lambda url,ua:listings if "company_tickers" in url else facts_data)
        imported=client_facts.annual_facts_partial(args.ticker,years,filed_on_or_before=args.filed)
        period_map={args.prior:args.fiscal_metadata["prior"],args.current:args.fiscal_metadata["target"]}
        if any(m["status"]!="verified" for m in period_map.values()):
            raise ValueError("; ".join(["Signal screening requires verified fiscal year labels",*(m["issue"] for m in period_map.values() if m.get("issue"))]))
        selected_facts=[]
        exclusions=[]
        for fact in imported.facts:
            if fact.period_end not in period_map or fact.accession!=args.accession:
                exclusions.append(asdict(fact))
                continue
            selected_facts.append(replace(fact,fiscal_year=period_map[fact.period_end]["fiscal_year"]))
        mappings=json.loads(args.concept_mappings.read_text(encoding="utf8")) if args.concept_mappings else []
        if not isinstance(mappings,list):
            raise ValueError("Concept mappings must be a list of review records")
        legacy_mappings=[r for r in mappings if r.get("discovery_path")!="label"]
        missing_keys=[(m.name,end) for m in imported.missing for end in period_map if end.startswith(str(m.fiscal_year))]
        html=(out/f"{args.ticker}.html").read_bytes()
        extra_facts, approved_issues=approved_missing_facts(legacy_mappings,selected_facts,facts_data,args.ticker,
            args.cik,args.accession,args.filed,period_map,company["filing"]["source_url"])
        selected_facts.extend(extra_facts)
        imported_revenue=[fact for fact in selected_facts if fact.name=="revenue"]
        fallback_revenue=verified_revenue_fallback(company,selected_facts,period_map,listings["0"]["title"])
        selected_facts.extend(fallback_revenue)
        selected_facts, original_mismatches, discovered=process_concept_candidates(
            html,args.cik,selected_facts,structured,
            company["filing"]["source_url"],facts_data,legacy_mappings)
        recovered_revenue={(fact.name,fact.period_end) for fact in selected_facts if fallback_revenue and fact.name=="revenue"}
        selected_facts,original_mismatches=statement_revenue(  # BC-95
            html,args.cik,company,imported_revenue,selected_facts,original_mismatches,period_map,listings["0"]["title"],structured,mappings)
        label_candidates,label_issues=discover_labels(
            html,company,[key for key in missing_keys if key not in recovered_revenue],structured)
        selected_facts.extend(approved_labels(label_candidates,mappings,company,period_map,label_issues))
        company["debt_financing"]=(structured_financing(html,company,facts_data,args.current,structured)
            or financing(html,period_map[args.current]["fiscal_year"],company["filing"]["source_url"]))
        original_mismatches.extend(label_issues)
        discovered.extend(label_candidates)
        for issue in original_mismatches:
            print("Concept diagnostic:",json.dumps(issue,ensure_ascii=True),flush=True)
        dump(out/"concept-diagnostics.json",original_mismatches)
        original_mismatches.extend(approved_issues)
        existing_ids={x["candidate_id"] for x in mappings}
        dump(out/"pending_concept_mappings.json",mappings+[x for x in discovered if x["candidate_id"] not in existing_ids])
        company["validated_facts"]=[asdict(f) for f in selected_facts]
        dump(out/"structured.json",company)
        ctx.period_map=period_map
        ctx.selected_facts=selected_facts
        ctx.imported=imported
        ctx.exclusions=exclusions
        ctx.original_mismatches=original_mismatches
        ctx.recovered_revenue=recovered_revenue


def company_screening(ctx):
    args=ctx.args
    if not ctx.should_screen:
        return
    period_map=ctx.period_map
    selected_facts=ctx.selected_facts
    prior_fy=period_map[args.prior]["fiscal_year"]
    current_fy=period_map[args.current]["fiscal_year"]
    screening=screen_with_details(selected_facts,args.ticker,prior_fy,current_fy)
    ctx.screening=screening


def company_selection(ctx):
    args=ctx.args
    out=ctx.out
    start=ctx.start
    selection=None
    if ctx.should_screen:
        automatic=ctx.automatic
        period_map=ctx.period_map
        selected_facts=ctx.selected_facts
        imported=ctx.imported
        exclusions=ctx.exclusions
        original_mismatches=ctx.original_mismatches
        recovered_revenue=ctx.recovered_revenue
        screening=ctx.screening
        question_bank=json.loads(QUESTION_BANK.read_text(encoding="utf8"))
        selection=build_s3_question_selection(screening,question_bank) if automatic else None
        dump(out/"screening.json",{"screening":screening,"selection":selection,"selected_facts":[asdict(f) for f in selected_facts],
             "source":"SEC Company Facts selected for the same 10-K, dates and matched to original consolidated iXBRL",
             "excluded_facts":exclusions,"original_mismatches":original_mismatches,
             "missing":[asdict(m) for m in imported.missing if not any(
                 (m.name,end) in recovered_revenue for end in period_map if end.startswith(str(m.fiscal_year)))]})
        if automatic:
            args.questions=[q["question_id"] for q in selection["questions"]]
    dump(out/"selection.json",selection if selection is not None else {"mode":"fixed","questions":args.questions})
    info={"structured_seconds":time.perf_counter()-start}
    dump(out/"run.json",info)
    ctx.info=info


def company_index(ctx):
    args=ctx.args
    out=ctx.out
    company=ctx.company
    info=ctx.info
    source_html=(out/f"{args.ticker}.html").read_text(encoding="utf-8-sig")
    company["financial_scope_definitions"]=filing_scope_definitions(source_html)
    if measure_check.switched_on():
        company["measure_scope"]=measure_check.filing_scope(source_html)
    dump(out/"structured.json",company)
    docs=paragraphs(source_html,company["filing"])
    bank=json.loads(QUESTION_BANK.read_text(encoding="utf8"))["questions"]
    client=OpenAI(timeout=60,max_retries=0)
    vectors=embed(client,[d["text"] for d in docs],info.setdefault("filing_embeddings",{}))
    info["passages"]=len(docs)
    dump(out/"run.json",info)
    ctx.docs=docs
    ctx.bank=bank
    ctx.client=client
    ctx.vectors=vectors



def company_collect(ctx,qid,r):
    out=ctx.out
    dump(out/(qid+".json"),r)
    print(qid,r["status"],r.get("error",r.get("evaluation_error","")),flush=True)


def main(argv=None):
    ctx=company_context(parse_arguments(argv))
    company_acquisition(ctx)
    company_validation(ctx)
    company_screening(ctx)
    company_selection(ctx)
    if not ctx.args.questions:
        generate_report(ctx.out)
        return
    company_index(ctx)
    had_error=False
    for qid in ctx.args.questions:
        r={}
        try:
            run_question(qid,ctx.bank[qid],ctx.company,ctx.docs,ctx.vectors,ctx.client,ctx.args,r)
            r["status"]="partial_execution" if "evaluation_error" in r else "completed"
        except Exception as err:
            r.update(status="error",error=f"{type(err).__name__}: {err}")
        had_error |= r["status"]!="completed"
        company_collect(ctx,qid,r)
    generate_report(ctx.out)
    if had_error:
        raise SystemExit(1)


if __name__=="__main__": main()
