"""Exercise the actual batch loop offline with provider stand-ins."""

import json
from pathlib import Path
from types import SimpleNamespace

import httpx
from openai import APITimeoutError
from pydantic import BaseModel

root = Path.home() / "Desktop/financial-analysis-agent"
experiments = root / "docs/S3-simplified-mvp/experiments"
last = experiments / "s3-two-question-live-2026-12-01"
source = (last / "s3_live_batch.py").read_text(encoding="utf-8")
source = source.replace("from openai import OpenAI", "from openai import APIError, OpenAI")
source = source.replace("    try:\n        question", '    stage = "retrieval"\n    try:\n        question')
source = source.replace('        reviews = env["classify"]', '        stage = "classification"\n        reviews = env["classify"]')
source = source.replace('        ids = env["selected_ids"]', '        stage = "answer"\n        ids = env["selected_ids"]')
source = source.replace(
    'except (ValueError, KeyError) as error:\n        item.update(status="error", error=str(error))',
    'except (APIError, ValueError, KeyError) as error:\n'
    '        item.update(status="error", error_stage=stage, error_type=type(error).__name__,\n'
    '                    error=str(error) if not isinstance(error, APIError) else type(error).__name__)',
)
assert 'except (APIError, ValueError, KeyError)' in source
source = source.replace('str(Path.cwd() / "s3-live-batch-runs")',
                        'os.getenv("S3_DIRECT_OUTPUT", str(Path.cwd() / "s3-live-batch-runs"))')
loop = compile(source[source.index("items = []"):], "batch loop", "exec")
notebook = json.loads((root / "notebooks/agent_development/57_s3_qinv_direct_evidence.ipynb").read_text(encoding="utf-8"))
bank = json.loads((root / "docs/S3-simplified-mvp/question-bank-s3-draft.json").read_text(encoding="utf-8"))
baseline = json.loads((experiments / "s3-two-question-replay-2026-12-01/two-question-result.json").read_text(encoding="utf-8"))
qids = ["Q_INV_001", "Q_REV_001"]

def replay(failed_qid, failure):
    def read(qid, name):
        return json.loads((last / f"{qid}_{name}.json").read_text(encoding="utf-8"))

    writes = {}
    def save(name, data):
        writes[name] = json.loads(json.dumps(data))

    env = {"RUN_LIVE": False, "usage": [], "save_json": save, "BaseModel": BaseModel}
    for i in (3, 5):
        exec("".join(notebook["cells"][i]["source"]).split("if RUN_LIVE:", 1)[0], env)

    def call_model(stage, schema, prompt, payload):
        qid = payload["scope"].endswith("ending inventory balance") and qids[0] or qids[1]
        rows = read(qid, "02_classifications")
        if qid == failed_qid:
            if failure == "timeout":
                raise APITimeoutError(request=httpx.Request("POST", "https://example.com"))
            rows = rows[:-1]
        env["save_json"]("01_relevance_response.json", {"passages": rows})
        return {"passages": rows}

    env["call_model"] = call_model
    query_ids = {bank["questions"][qid]["question"]: qid for qid in qids}
    def embed(model, input):
        return SimpleNamespace(usage=SimpleNamespace(total_tokens=0),
                               data=[SimpleNamespace(embedding=query_ids[input])])
    from openai import APIError
    exec(loop, dict(env=env, save=save, baseline=baseline, bank=bank, APIError=APIError,
                    client=SimpleNamespace(embeddings=SimpleNamespace(create=embed)),
                    embedding_model="stub", passages=[], vectors=[],
                    rank_passages=lambda p, v, qid, top_k: read(qid, "retrieval"),
                    deduplicate_ranked=lambda rows, top_k: rows))
    batch = writes["batch-result.json"]
    error = next(row for row in batch["items"] if row["question_id"] == failed_qid)
    good = next(row for row in batch["items"] if row["question_id"] != failed_qid)
    assert error["status"] == "error" and error["error_stage"] == "classification"
    assert error["error_type"] == ("APITimeoutError" if failure == "timeout" else "ValueError")
    expected = "reviewed_explanation_available" if failure == "timeout" else "gap_retained"
    assert good["status"] == expected and good["answer"]["disclosures"]
    if failure == "missing_id":
        assert len(writes[failed_qid + "_01_relevance_response.json"]["passages"]) == 14
    return {"failure": failure, "batch": batch, "saved_artifact_names": sorted(writes)}

results = [replay(qids[0], "timeout"), replay(qids[1], "missing_id")]
Path("s3_batch_isolated.py").write_text(source, encoding="utf-8")
Path("s3-isolation-results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print("Both offline scenarios passed.")
