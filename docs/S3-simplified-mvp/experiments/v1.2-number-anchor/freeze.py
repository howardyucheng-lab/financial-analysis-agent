import hashlib, json, datetime
from pathlib import Path
H = Path(__file__).resolve().parent; P = "FREEZE.json"
assert not (H / P).exists(), "already frozen"
names = ["PLAN.zh-TW.md", "anchor_rule.py", "na_common.py", "faults.py", "coincidence.py", "replay_anchor.py", "population.py", "evaluate.py"]
deps = ["../v1.2-parser-investigation/common.py", "../v1.2-parser-investigation/candidate.py", "../v1.2-parser-investigation/replay_settings.py"]
json.dump({"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "validation_filings_opened_before": False, "sha256": {n: hashlib.sha256((H / n).read_bytes()).hexdigest() for n in names + deps}}, open(H / P, "w"), indent=1)
print((H / P).read_text())
