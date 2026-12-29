"""Acceptance A4: repeats the 34,016 faults of the validated reader (../v1.2-statement-reader/faults.py) without touching its records.
The production module copies only the table-finding part of that reader; tests/test_s3_statement_fallback.py checks the copy.
python reader_faults.py"""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-statement-reader"))
import faults as X, sr_common as C

if __name__ == "__main__":
    tot = collections.defaultdict(lambda: [0, 0]); skip = set(); jobs = [(c, i) for c in C.cases() for i in range(X.PARTS)]
    with ProcessPoolExecutor(12) as ex:
        for cid, o, note in ex.map(X.run, jobs):
            if o is None: skip.add((cid, str(note))); continue
            for k, (n, l, d) in o.items(): tot[k][0] += n; tot[k][1] += l
    old = json.loads((HERE.parent / "v1.2-statement-reader/faults.json").read_text(encoding="utf-8"))["faults"]
    out = {"injected": sum(n for n, _ in tot.values()), "leaked": sum(l for _, l in tot.values()), "same_as_saved_record": {k: v for k, v in sorted(tot.items())} == {k: [v["injected"], v["leaked"]] for k, v in sorted(old.items())}, "by_fault": dict(tot), "not_tested": sorted(skip)}
    (HERE / "reader-faults.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print({k: v for k, v in out.items() if k != "by_fault"})
