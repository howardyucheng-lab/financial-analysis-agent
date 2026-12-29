"""Retrieval F drops a passage whose text equals the last heading of its own path. Does P1 change that list?"""
from concurrent.futures import ProcessPoolExecutor
import anchor as A, common as C
def one(t):
    import candidate as K
    from s3_context_expansion import is_trigger
    n = K.S.normalize; raw = C.html(t, True); a, b = K.paths(raw, C.FILING), K.paths(raw, C.FILING, True)
    ex = lambda ds: {d["id"][-5:]: d["text"][:70] for d in ds if d["section_path"] and n(d["section_path"][-1]) == n(d["text"])}
    x, y = ex(a), ex(b); return t, len(x), len(y), {k: v for k, v in y.items() if k not in x}, {k: v for k, v in x.items() if k not in y}, sum(map(is_trigger, a))
if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(one, [t for g in C.GROUPS.values() for t in g]): print(*r)
