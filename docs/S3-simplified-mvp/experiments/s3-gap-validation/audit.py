"""Replay saved sufficiency cases and verify a fresh run."""
import json
import sys
from pathlib import Path

root=Path.home()/"Desktop/financial-analysis-agent"
exp=root/"docs/S3-simplified-mvp/experiments"
sys.path.insert(0,str(exp/"stage6c-source-basis-replay"))
from replay import guard
read=lambda p:json.loads(p.read_text(encoding="utf8"))
control=read(exp/"stage6c-model-ab/walmart_working_capital.json")
review=read(exp/"stage6c-model-ab/comparison.json")["cases"]["walmart_working_capital"]["B"]["review"]
link,=control["parsed"]["links"]
source=control["source"]
output=guard({**link,"evidence_id":source["id"]},source,review,"ending_inventory")
assert output["status"]=="partial" and output["gap_open"] and source["id"] in output["supporting_ids"]
wmt=read(exp/"stage6c-mvp-integration/raw/WMT-Q_INV_001.json")
assert wmt["registry"]["requirements"][1]["llm_evaluation"]["status"]=="unsupported"
assert wmt["final_answer"]["information_gaps"]==wmt["registry"]["unconfirmed"]
assert wmt["assembled"]["items"]
sbux=read(exp/"stage6c-mvp-integration/raw/SBUX-Q_OCF_001.json")
assert sbux["registry"]["requirements"][1]["llm_evaluation"]["status"]=="supported"
assert not sbux["registry"]["unconfirmed"] and sbux["assembled"]["items"]
live=Path(sys.argv[1])
results={}
for q in ("Q_REV_001","Q_INV_001","Q_OCF_001"):
    d=read(live/(q+".json"))
    assert d["status"]=="completed"
    assert d["registry"]["unconfirmed"]==d["information_gaps"]
    assert d["financial_metrics"] and all(m["source_urls"] for m in d["financial_metrics"])
    assert all("retrieved so far" in x["reason"] for x in d["information_gaps"] if x["requirement_id"]=="R2")
    approved={e["id"] for e in d["evidence"]}
    assert all(set(c["evidence_ids"])<=approved for c in d["claims"])
    results[q]={"r2":d["registry"]["requirements"][1]["llm_evaluation"]["status"],
                "gap_count":len(d["information_gaps"]),"claims":d["claims"],"metrics":d["financial_metrics"]}
assert results["Q_INV_001"]["r2"]!="supported"
assert results["Q_REV_001"]["r2"]=="partial"
assert all("United States" in c["claim"] for c in results["Q_REV_001"]["claims"] if any(i.endswith("p0698") for i in c["evidence_ids"]))
out={"live":results,"offline":{"WMT_Q_INV":"unsupported and gap retained",
     "WMT_p0443":"partial and gap retained when supplied as a fixed input",
     "SBUX_Q_OCF":"supported with no R2 gap"}}
Path(__file__).with_name("comparison.json").write_text(json.dumps(out,indent=2),encoding="utf8")
print("Offline controls and three live outputs passed structural checks.")
