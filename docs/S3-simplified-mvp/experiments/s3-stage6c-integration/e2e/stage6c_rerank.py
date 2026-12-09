import sys,json,hashlib
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForSequenceClassification
p=Path(sys.argv[1])
revision="233902d25c440f23af6f7d6e94d2946bac0bee0a"
snap=Path.home()/".cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots"/revision
assert hashlib.sha256((snap/"model.safetensors").read_bytes()).hexdigest()=="821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae"
tok=AutoTokenizer.from_pretrained(snap,local_files_only=True)
model=AutoModelForSequenceClassification.from_pretrained(snap,local_files_only=True).eval()
for f in sorted(p.glob("*-retrieval.json")):
 d=json.loads(f.read_text(encoding="utf8"))
 for q in d["questions"].values():
  rows=q["semantic"]
  batch=tok([q["question"]]*len(rows),[x["text"] for x in rows],padding=True,truncation=True,return_tensors="pt")
  with torch.inference_mode(): scores=model(**batch).logits.flatten().tolist()
  q["reranked"]=[dict(rows[i],cross_encoder_score=scores[i]) for i in sorted(range(len(rows)),key=lambda i:(-scores[i],i))]
 (p/f.name.replace("-retrieval","-ranked")).write_text(json.dumps(d,indent=2),encoding="utf8")
 print(f.name,flush=True)
