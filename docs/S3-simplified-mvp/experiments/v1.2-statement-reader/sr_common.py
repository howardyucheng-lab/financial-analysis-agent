"""Filing inventory for the Layer 1 validation. The nine final held-out companies are refused. No network."""
import glob, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]
sys.path.insert(0, str(EXP / "v1.2-number-anchor")); import na_common as NA
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "src")]
REFUSED = NA.P.REFUSED
COMPANIES = NA.DEV + list(NA.VALIDATION)


def html_only(t):
    assert t not in REFUSED
    return NA.validation_html(t) if t in NA.VALIDATION else NA.dev_html(t)


def cases():
    """[(case id, ticker, run folder or None)]: every distinct filing with saved Company Facts, then the HTML-only ones."""
    best = {}
    for f in sorted(glob.glob(str(EXP / "**/settings.json"), recursive=True) + glob.glob(str(ROOT / "var/runs/**/settings.json"), recursive=True)):
        p = Path(f).parent; s = json.loads((p / "settings.json").read_text(encoding="utf-8"))
        t = s.get("ticker") if isinstance(s, dict) else None
        if not t or t in REFUSED or t not in COMPANIES or not (p / f"{t}.html").is_file() or not (p / f"{t}.json").is_file(): continue
        m = p / "fiscal-metadata.json"; ok = m.is_file() and all(x["status"] == "verified" for x in json.loads(m.read_text(encoding="utf-8")).values())
        key = (t, s["accession"]); rank = (ok, (p / "structured.json").is_file(), p.stat().st_mtime)
        if key not in best or rank > best[key][0]: best[key] = (rank, p)
    out = [(f"{t}-{s['current'][:4]}", t, v[1]) for (t, a), v in best.items() for s in [json.loads((v[1] / "settings.json").read_text(encoding="utf-8"))]]
    seen = {t for _, t, _ in out}
    return sorted(out) + [(t, t, None) for t in COMPANIES if t not in seen]


def case_html(c): return (c[2] / f"{c[1]}.html").read_text(encoding="utf-8-sig") if c[2] else html_only(c[1])
