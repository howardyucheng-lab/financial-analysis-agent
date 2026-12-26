"""After the result (exploratory): company-level change statements that the population missed because the metric is worded differently."""
import json, re, sys
import na_common as C
G = C.P.engine(); seen = {(x["t"], x["id"]) for x in json.load(open(C.HERE / "population-validation.json", encoding="utf-8"))}
RX = re.compile(r"\b(?:sales|revenues?|profit|earnings|net (?:income|loss)|operating (?:income|loss|margin)|operating activities|interest expense|inventor)\b", re.I); CH = re.compile(r"\b(?:increas|decreas|higher|lower|declin|grew|growth|up|down|compared)\w*\b", re.I); W = re.compile(r"\b(?:worldwide|total|consolidated|company['’]s|we|our|overall|net loss|profit)\b", re.I)
for t in C.VALIDATION:
    for d in G["paragraphs"](C.validation_html(t), C.P.FILING):
        if (t, d["id"]) in seen: continue
        x = next((s for s in re.split(r"(?<=[.;])\s+(?=[A-Z•])", d["text"]) if RX.search(s) and CH.search(s) and W.search(s) and re.search(r"\b20(?:24|25)\b|prior year", s) and re.search(r"due|driven|result|attribut|reflect|\d ?%|\$\d", s)), None)
        if x and len(d["text"]) < 1800 and not re.search(r"note|item 1a|risk|legal", d["section_path"][-1], re.I): print(t, d["id"][-5:], "|", d["section_path"][-1][:35], "|", x[:260])
