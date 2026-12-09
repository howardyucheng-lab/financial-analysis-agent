"""Join independent supplemental judgments to recorded evidence without changing frozen gold."""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(folder):
    review = read(folder / "new-top15-review-input.json")
    judgments = read(HERE / "supplemental-judgments.json")
    joined = {}
    for case, candidates in review.items():
        rows = []
        short_ids = set()
        for identity, record in candidates.items():
            short_id = identity.rsplit("-", 1)[-1]
            if "-table-" in identity:
                short_id = "table-" + short_id
            short_ids.add(short_id)
            label, reason = judgments[case][short_id]
            rows.append({"id": identity, "label": label, "reason": reason, **record})
        assert short_ids == judgments[case].keys()
        joined[case] = rows
    added = [{"case": case, **row} for case, rows in joined.items() for row in rows
             if row["label"] in {"Direct", "Partial"}]
    result = {"status": judgments["status"],
         "reviewed_count": sum(len(rows) for rows in joined.values()), "new_positive_candidates": added,
         "judgments_sha256": sha(HERE / "supplemental-judgments.json"),
         "vector_file_sha256": {p.name: sha(p) for p in folder.glob("*-vectors.npz")}, "cases": joined}
    with (folder / "new-top15-reviewed.json").open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?", default=HERE / "run-01")
    main(parser.parse_args().output)
