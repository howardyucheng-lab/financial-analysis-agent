"""Sensitivity of the number check: change one shown digit at a time in saved answers and count how many are caught."""
import json, re
import score_e2e as S
caught = total = 0
missed = []
for c in S.CASES:
    fi = S.final_input(c); vals = S.source_values(fi)
    for arm in ("luna", "mini"):
        r = json.loads((S.HERE / f"runs/part2/{arm}-r1/{c['ticker']}-{c['question']}.json").read_text(encoding="utf-8"))
        for cl in r["claims"] or []:
            for shown, v, tol, kind in S.amounts(cl["claim"]):
                d = re.search(r"\d[\d,.]*", shown).group(0).rstrip(".,")
                bad = shown.replace(d, d[:-1] + str((int(d[-1]) + 3) % 10), 1)
                for _, v2, t2, k2 in S.amounts(bad):
                    total += 1
                    ok = not any(abs(v2 - s) <= t2 * 1.0001 + 1e-9 for s in vals[k2])
                    caught += ok
                    if not ok: missed.append((c["ticker"], c["question"], shown, bad))
print("altered numbers caught", caught, "/", total, missed[:10])
