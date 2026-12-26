import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; PI = EXP / "v1.2-parser-investigation"
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(PI))
import common as P  # the parser-investigation helpers
DEV = [t for g in P.GROUPS.values() for t in g]
VALIDATION = {"AAPL": "s3-stage6b-cross-company/source-cache.zip", "WMT": "s3-stage6b-cross-company/source-cache.zip", "COST": "stage7-costco-holdout/source-cache.zip",
              "CAT": "mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip", "INTC": "mvp-cross-company-holdout-preflight/exploratory-intc-source.zip",
              "JNJ": "mvp-cross-company-holdout-preflight/holdout-source-cache.zip"}
def dev_html(t): return P.html(t, True)
def validation_html(t):
    """Opens a validation filing. Refused until FREEZE.json exists and every frozen file still has its recorded hash."""
    import hashlib, json
    from zipfile import ZipFile
    f = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))["sha256"]
    bad = [n for n, h in f.items() if hashlib.sha256((HERE / n).read_bytes()).hexdigest() != h]
    if bad: raise SystemExit("changed after freeze: " + ", ".join(bad))
    with ZipFile(EXP / VALIDATION[t]) as z: return z.read(f"{t}.html").decode("utf-8-sig")
