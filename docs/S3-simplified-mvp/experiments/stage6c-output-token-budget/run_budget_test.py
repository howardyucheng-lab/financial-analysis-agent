"""Replay only the two Stage 6C Sol failures with a 5,200-token ceiling."""
import hashlib
import importlib.util
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here = Path(__file__).resolve().parent
repo = Path.home() / "Desktop/financial-analysis-agent"
prior = repo / "docs/S3-simplified-mvp/experiments/stage6c-expanded-model-ab"
sys.path.insert(0, str(prior))
from run_expanded import read, save, load_dotenv


def main():
    original = (prior / "run_expanded.py").read_text(encoding="utf8")
    assert original.count("2600") == 2
    runner_path = here / "runner_5200.py"
    modified = original.replace("2600", "5200")
    if runner_path.exists():
        assert runner_path.read_text(encoding="utf8") == modified
    else:
        runner_path.write_text(modified, encoding="utf8")
    spec = importlib.util.spec_from_file_location("runner_5200", runner_path)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    saved = read(prior / "inputs.json")
    assert saved["prompt"] == runner.PROMPT
    jobs = []
    verification = {}
    for case in ("SBUX-Q_OPM_001", "SBUX-Q_REV_001"):
        record = saved["cases"][case]
        baseline = read(prior / "raw" / (case + "--sol--1.json"))
        message = json.dumps(record["payload"], ensure_ascii=False)
        digest = hashlib.sha256((runner.PROMPT + "\n" + message).encode("utf8")).hexdigest()
        assert digest == baseline["input_sha256"]
        assert baseline["error"].startswith("LengthFinishReasonError")
        assert runner.settings["sol"] == (baseline["model_requested"], baseline["reasoning_effort"])
        assert len(record["sources"]) == len(record["payload"]["passages"]) == 15
        jobs.append((case, "sol", 1, record))
        verification[case] = {"input_sha256": digest, "prior_output_token_limit": 2600,
                              "output_token_limit": 5200, "baseline_file": case + "--sol--1.json"}
    save(here / "pairing.json", verification)
    load_dotenv(repo / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OpenAI credential unavailable")
    (here / "raw").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(runner.invoke, jobs))


if __name__ == "__main__":
    main()
