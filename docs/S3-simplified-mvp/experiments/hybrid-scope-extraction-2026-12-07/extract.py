"""Isolated structural candidate extraction for scope review."""
import json,re,sys,hashlib
from pathlib import Path
from zipfile import ZipFile
from bs4 import BeautifulSoup
root=Path.home()/"Desktop/financial-analysis-agent"
sys.path.insert(0,str(root/"scripts"))
from s3_scope import filing_scope_definitions
exp=root/"docs/S3-simplified-mvp/experiments"
raw={"CAT":Path("s3-formal-run/cat-fixed-recheck/CAT.html").read_bytes()}
with ZipFile(exp/"s3-stage6b-cross-company/source-cache.zip") as z:
 for n in ("AAPL","WMT"):raw[n]=z.read(n+".html")
out={}
for name,html in raw.items():
 soup=BeautifulSoup(html,"html.parser"); rows=[]
 for i,node in enumerate(soup.find_all(["div","p"]),1):
  if node.find(["div","p","table"]) or node.find_parent(["table","ix:header","ix:hidden","script","style"]):continue
  text=" ".join(node.get_text(" ",strip=True).split())
  if len(text)>700 or len(text)<20:continue
  spans=[s for s in node.find_all(["b","strong","span"]) if s.get_text(strip=True)]
  bold=[s for s in spans if s.name in {"b","strong"} or re.search(r"font-weight:\s*(bold|[7-9]00)",s.get("style",""),re.I)]
  # Definition format uses an initial emphasized term followed by a dash and prose.
  if not bold or not re.match(r"^(?:\d+[.)]?\s*)?.{2,100}?\s*[—–]\s+\S",text):continue
  term=" ".join(bold[0].get_text(" ",strip=True).split()).strip(" —–")
  if term and text.find(term)<12:rows.append({"index":len(rows)+1,"location":f"html:{node.name}:{i}","text":text})
 out[name]={"sha256":hashlib.sha256(html).hexdigest(),"candidates":rows,"current":filing_scope_definitions(html)}
 print(name,"candidates",len(rows),"current",len(out[name]["current"]),flush=True)
Path("scope-hybrid-experiment").mkdir(exist_ok=True)
Path("scope-hybrid-experiment/candidates.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf8")
