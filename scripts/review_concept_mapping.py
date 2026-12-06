"""Review a candidate mapping; approval is scoped to its original company and filing."""
import argparse,json,os,tempfile
from pathlib import Path
from s3_concept_discovery import approve

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("candidate_id")
    parser.add_argument("--decision",choices=("approved","rejected"),required=True)
    parser.add_argument("--reviewer",required=True)
    parser.add_argument("--reason",required=True)
    parser.add_argument("--finance-lease-scope",choices=("included","excluded"))
    args=parser.parse_args()
    records=json.loads(args.file.read_text(encoding="utf8"))
    if args.decision=="approved":
        row=next((r for r in records if r["candidate_id"]==args.candidate_id),None)
        if row and row.get("discovery_path")=="label" and not args.finance_lease_scope:
            parser.error("Label-based debt approval requires --finance-lease-scope")
        if row and args.finance_lease_scope:
            row["finance_lease_scope"]=args.finance_lease_scope
    approve(records,args.candidate_id,args.reviewer,args.reason,args.decision)
    fd,path=tempfile.mkstemp(prefix=".concept-review-",suffix=".json",dir=args.file.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf8") as f:
            json.dump(records,f,indent=2,ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(path,args.file)
    finally:
        if os.path.exists(path):
            os.unlink(path)
    print(args.decision,args.candidate_id)

if __name__=="__main__":main()
