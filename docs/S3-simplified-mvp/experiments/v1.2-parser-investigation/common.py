"""Filing groups and loading. The nine final held-out companies are refused; sealed filings need an explicit flag."""
import runpy, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXP, ROOT = HERE.parent, HERE.parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
REFUSED = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}
PROD = "../productization/demo-msft-nvda/var"
FILES = {
    "CF": "v1.2-e2e-paired/runs/primary/F-forced-CF/CF.html", "RTX": "v1.2-e2e-paired/runs/primary/F-forced-RTX/RTX.html",
    "DVN": "v1.2-e2e-paired/runs/primary/F-forced-DVN/DVN.html", "MSI": "v1.1-baseline/live-MSI/MSI.html",
    "SBUX": "demo-sbux/live-SBUX/SBUX.html", "MDLZ": "three-company-golden-preflight/sources/MDLZ.html",
    "UNP": "unp-orcl-offline-preflight/front-half-bc55/UNP/UNP.html", "VZ": "held-out-shw-vz/sources/VZ/VZ.html",
    "NVDA": PROD + "/NVDA/output/NVDA.html", "KO": "s3-question-coverage-integration/live/KO.html",
    "SHW": "held-out-shw-vz/sources/SHW/SHW.html", "MSFT": PROD + "/MSFT/output/MSFT.html",
    "ORCL": "unp-orcl-offline-preflight/front-half-bc55/ORCL/ORCL.html", "PEP": "pep-one-click-candidate-acceptance/live-01/PEP.html",
    **{t: f"v1.1-baseline/live-{t}/{t}.html" for t in ("ED", "GIS", "NOC", "RCL", "TKO", "WST")},
    **{t: f"v1.1-semantic-shadow/live-heldout/{t}/{t}.html" for t in ("BALL", "CVS", "FE", "FFIV", "HRL", "LUV", "NFLX", "TJX", "WMB")}}
GROUPS = {"dev": ["CF", "RTX", "DVN", "MSI"], "regression": ["SBUX", "MDLZ", "UNP", "VZ", "NVDA", "KO", "SHW", "MSFT", "ORCL", "PEP"],
          "survey": ["ED", "GIS", "NOC", "RCL", "TKO", "WST"], "sealed": ["BALL", "CVS", "FE", "FFIV", "HRL", "LUV", "NFLX", "TJX", "WMB"]}
FILING = {"accession": "X", "ticker": "T"}


def html(t, unseal=False):
    if t in REFUSED or (t in GROUPS["sealed"] and not unseal):
        raise SystemExit("refused filing: " + t)
    return (EXP / FILES[t]).read_text(encoding="utf-8-sig")


def engine():
    return runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))
