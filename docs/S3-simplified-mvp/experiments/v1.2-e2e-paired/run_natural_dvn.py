"""DVN natural-trigger validation (developer-approved 2026-12-15): same as run_paired.py, except that a single
query text missing from the cache is embedded with the real API (text-embedding-3-small) and recorded.
run_paired.py itself is left unchanged. Document texts must still match the cache.

  python run_natural_dvn.py
"""
import json
from pathlib import Path

import run_paired as P

HERE = Path(__file__).resolve().parent
EMBED_LEDGER = HERE / "embedding-usage-natural.json"
CACHED_EMBED = P.make_embed
EMBED_CAP_USD = 0.001  # far above 4 short queries; the overall experiment stays within USD 1.00


def make_embed(table, log):
    cached = CACHED_EMBED(table, log)

    def embed(client, texts, record):
        if len(texts) == 1 and texts[0] not in table["queries"]:
            data = json.loads(EMBED_LEDGER.read_text(encoding="utf-8")) if EMBED_LEDGER.exists() else {"calls": [], "usd": 0.0}
            if data["usd"] + 0.0001 > EMBED_CAP_USD:
                raise SystemExit("embedding cap reached")
            out = P.ORIGINAL["embed"](client, texts, record)
            usd = record["tokens"] * 0.02 / 1e6
            data["calls"].append({"text": texts[0], "tokens": record["tokens"], "usd": usd})
            data["usd"] += usd
            EMBED_LEDGER.write_text(json.dumps(data, indent=1), encoding="utf-8")
            log.append({"texts": 1, "embedded_live": True, "tokens": record["tokens"]})
            return out
        return cached(client, texts, record)
    return embed


if __name__ == "__main__":
    for arm in ("A", "F"):
        out = HERE / "runs" / "natural" / f"{arm}-natural-DVN"
        if out.exists():
            import shutil
            shutil.move(str(out), str(out.with_name(out.name + "-aborted")))
        P.make_embed = make_embed
        meta = P.run_one("DVN", arm, "natural", out, refuse=False, questions=P.QUESTIONS)
        print(out.name, meta["exit"], meta["seconds"], flush=True)
