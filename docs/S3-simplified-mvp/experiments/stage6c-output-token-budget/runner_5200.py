"""Stage 6C fixed-candidate paired model test and repeated controls."""
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from openai import LengthFinishReasonError

here = Path(__file__).resolve().parent
root = Path.home() / "Desktop/financial-analysis-agent"
exp = root / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(exp / "stage6c-model-ab"))
from run import (PROMPT, Link, PassageReview, RequirementEvaluation, unique_object, create_model,
                 ConfigDict, ChatOpenAI, read)

settings = {
    "mini": ("gpt-5.4-mini-2026-03-17", "none"),
    "sol": ("gpt-6.2-sol", "medium"),
}
archive = exp / "s3-stage6c-integration/final"

def save(path, record):
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf8")

def make_inputs():
    records = {}
    for path in sorted(archive.glob("???*-Q_*_001-integration.json")):
        original = read(path)
        old = original["payload"]
        sources = old["passages"]
        ids = [row["id"] for row in sources]
        assert ids == original["selected"] and len(ids) == len(set(ids)) == 15, path.name
        payload = {**old, "passages": [
            {"index": index, "section": row.get("section", ""), "text": row["text"]}
            for index, row in enumerate(sources, 1)
        ]}
        records[path.name.removesuffix("-integration.json")] = {
            "payload": payload, "sources": sources, "archive_file": path.name,
        }
    assert len(records) == 18, list(records)
    for path in sorted((exp / "stage6c-model-ab").glob("*.json")):
        if path.stem == "comparison":
            continue
        a = read(exp / "stage6c-span-test" / path.name)
        b = read(path)
        assert a["payload"] == b["payload"] and a["prompt"] == b["prompt"] == PROMPT
        records[path.stem] = {"payload": b["payload"], "sources": [b["source"]],
                              "archive_file": path.name, "control": True}
    assert len(records) == 23
    return records

def schema_for(count):
    reviews = create_model("IndexedReviews", __config__=ConfigDict(extra="forbid"),
                           **{f"p{i}": (PassageReview, ...) for i in range(1, count + 1)})
    return create_model("BasisRecognition", __config__=ConfigDict(extra="forbid"),
                        passages=(reviews, ...), requirement_evaluations=(list[RequirementEvaluation], ...),
                        links=(list[Link], ...))

def invoke(job):
    name, arm, trial, record = job
    path = here / "raw" / f"{name}--{arm}--{trial}.json"
    if path.exists():
        return
    payload = record["payload"]
    model_name, effort = settings[arm]
    message = json.dumps(payload, ensure_ascii=False)
    result = {"model_requested": model_name, "reasoning_effort": effort, "output_token_limit": 5200,
              "input_sha256": hashlib.sha256((PROMPT + "\n" + message).encode("utf8")).hexdigest()}
    start = time.perf_counter()
    try:
        model = ChatOpenAI(model=model_name, reasoning_effort=effort, max_tokens=5200,
                           max_retries=0, timeout=90, use_responses_api=False)
        response = model.with_structured_output(schema_for(len(payload["passages"])), method="json_schema",
                                                strict=True, include_raw=True).invoke(
            [("system", PROMPT), ("human", message)])
        raw = response["raw"]
        result.update(raw=raw.content, metadata=raw.response_metadata, usage=raw.usage_metadata)
        json.loads(raw.content, object_pairs_hook=unique_object)
        if response["parsed"] is None:
            raise ValueError(str(response["parsing_error"]))
        result["parsed"] = response["parsed"].model_dump()
    except LengthFinishReasonError as exc:
        completion = exc.completion
        usage = completion.usage
        result.update(error="LengthFinishReasonError", raw=completion.choices[0].message.content,
                      metadata={"finish_reason": completion.choices[0].finish_reason,
                                "id": completion.id, "model_name": completion.model},
                      usage={"input_tokens": usage.prompt_tokens, "output_tokens": usage.completion_tokens,
                             "total_tokens": usage.total_tokens,
                             "input_token_details": {"cache_read": getattr(usage.prompt_tokens_details, "cached_tokens", None) or 0},
                             "output_token_details": {"reasoning": getattr(usage.completion_tokens_details, "reasoning_tokens", None)}})
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {str(exc)[:250]}"
    result["seconds"] = time.perf_counter() - start
    save(path, result)
    print(name, arm, trial, result.get("error", "completed"), flush=True)

def main():
    records = make_inputs()
    if not (here / "inputs.json").exists():
        save(here / "inputs.json", {"prompt": PROMPT, "cases": records})
    if "--prepare" in sys.argv:
        return
    load_dotenv(root / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OpenAI credential unavailable")
    (here / "raw").mkdir(exist_ok=True)
    jobs = []
    for name, record in records.items():
        for arm in settings:
            run_numbers = (2, 3) if record.get("control") else (1,)
            jobs.extend((name, arm, t, record) for t in run_numbers)
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(invoke, jobs))

if __name__ == "__main__":
    main()
