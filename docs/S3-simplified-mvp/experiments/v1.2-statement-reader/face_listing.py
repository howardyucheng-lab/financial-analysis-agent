"""Printed text (tags ignored) of the rows behind every fallback-only value, for reading by a person.  python face_listing.py"""
import json, re
from bs4 import BeautifulSoup
import sr_common as C
def cells(tr): return [x for x in (" ".join(td.get_text(" ").split()) for td in tr.find_all(["td", "th"])) if x and x not in {"$", ")", "%"}]
def main():
    R = [r for r in json.loads((C.HERE / "comparison.json").read_text(encoding="utf-8")) if r["source"] == "fallback_recovered"]; B = json.loads((C.HERE / "reader-b.json").read_text(encoding="utf-8")); cs = {c[0]: c for c in C.cases()}
    for cid in dict.fromkeys(r["case"] for r in R):
        tabs = BeautifulSoup(C.case_html(cs[cid]), "html.parser").find_all("table"); shown = set()
        for m in dict.fromkeys(r["metric"] for r in R if r["case"] == cid):
            v = {r["end"]: B[cid]["values"][f"{m}|{r['end']}"] for r in R if r["case"] == cid and r["metric"] == m}; x = next(iter(v.values())); t = tabs[x["table"] - 1]; trs = t.find_all("tr")
            if x["table"] not in shown:
                shown.add(x["table"]); near = [str(s) for s in t.find_all_previous(string=re.compile(r"\w"), limit=6)][::-1]
                print(f"\n{cid} table {x['table']} | {' '.join(' '.join(near).split())[-150:]} | HEAD {[c for tr in trs[:5] for c in cells(tr)][:7]}")
            print(f"  {m:26} PRINTED {cells(trs[x['row'] - 1])[:4]}  READ {[(e, str(int(float(q['value']))//(10**q['scale'])) if float(q['value'])%(10**q['scale'])==0 else float(q['value'])/10**q['scale']) for e, q in sorted(v.items(), reverse=True)]}")
if __name__ == "__main__": main()
