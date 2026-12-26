"""Which headings P1 removes, per company (label: number of passages that lost it)."""
import sys, collections
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "v1.2-parser-investigation"))
import common as C
def one(t):
    import candidate as K
    raw = C.html(t, True); a = K.paths(raw, C.FILING); b = K.paths(raw, C.FILING, True)
    lost = collections.Counter(h for x, y in zip(a, b) for h in x["section_path"] if h not in y["section_path"])
    return t, lost.most_common(6)
if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex:
        for t, l in ex.map(one, "CF RTX DVN SBUX NVDA NOC RCL TKO BALL LUV".split()): print(t, l)
