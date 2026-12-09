"""Replay saved SEC and model boundaries through the compiled and sequential workflows."""

import copy
import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_graph
import run_s3_mvp as app
import run_s3_one_click as one_click

EX = ROOT / "docs/S3-simplified-mvp/experiments"
RUNS = {
    "SBUX": EX / "bc56-company-level-scope/sbux-rerecord/live-01",  # re-recorded on BC-56 candidate
    "PEP": EX / "pep-one-click-candidate-acceptance/live-01",
    "KO": EX / "ko-e2e-retrieval-evaluation/live-01",
}


def read(path):
    return json.loads(path.read_bytes())


def stable(value):
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items()
                if k not in {"seconds", "output", "top15_scores"}
                and not k.endswith("_seconds")}
    if isinstance(value, list):
        return [stable(v) for v in value]
    return value


class Replay:
    def __init__(self, fixture, mode):
        self.fixture = fixture
        self.settings = read(fixture / "settings.json")
        self.meta = read(fixture / "fiscal-metadata.json")
        self.source = {p.stem: read(p) for p in fixture.glob("Q_*.json")}
        self.mode = mode
        self.calls = []
        self.output = None
        self.ticker = self.settings["ticker"]
        self.queries = [row["retrieval_query"] for row in self.source.values() if "retrieval_query" in row]
        self.company_facts = read(fixture / f"{self.ticker}.json")
        if mode == "missing":
            self.company_facts["facts"]["us-gaap"] = {}
        self.sec = self.sec_responses()

    def sec_responses(self):
        cfg = self.settings
        rows = []
        for label in ("target", "prior"):
            _, accession, document = self.meta[label]["source_url"].rsplit("/", 3)[1:]
            rows.append({"form": "10-K", "reportDate": self.meta[label]["period_end"],
                         "filingDate": cfg["filed"] if label == "target" else self.meta["target"]["period_end"],
                         "accessionNumber": f"{accession[:10]}-{accession[10:12]}-{accession[12:]}",
                         "primaryDocument": document})
        return {
            "https://www.sec.gov/files/company_tickers.json": json.dumps(
                {"0": {"ticker": self.ticker, "cik_str": cfg["cik"]}}).encode(),
            f"https://data.sec.gov/submissions/CIK{cfg['cik']:010d}.json": json.dumps(
                {"cik": cfg["cik"], "filings": {"recent": {k: [r[k] for r in rows] for k in rows[0]}}}).encode(),
            self.meta["target"]["source_url"]: (self.fixture / f"{self.ticker}.html").read_bytes(),
            self.meta["prior"]["source_url"]: (self.fixture / f"{self.ticker}-prior-10k.html").read_bytes(),
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cfg['cik']:010d}.json":
                json.dumps(self.company_facts).encode(),
        }

    def open_url(self, request, **kwargs):
        assert request.full_url in self.sec
        result = io.BytesIO(self.sec[request.full_url])
        result.status = 200
        return result

    def embed(self, client, texts, record):
        width = len(self.queries) + 1
        if len(texts) == 1:
            axis = self.queries.index(texts[0])
            self.calls.append(("query", axis))
            query = np.zeros((1, width))
            query[0, axis] = 1
            saved, = [row for row in self.source.values() if row.get("retrieval_query") == texts[0]]
            record.update(saved["query_embedding"])
            return query
        self.calls.append(("index", len(texts)))
        # Historical embedding responses are unavailable. Encode the saved rank order
        # into deterministic unit vectors; production cosine and deduplication still run.
        filing = read(self.output / "structured.json")["filing"]
        docs = app.paragraphs((self.output / f"{self.ticker}.html").read_text(encoding="utf-8-sig"), filing)
        by_id = {doc["id"]: i for i, doc in enumerate(docs)}
        assert texts == [doc["text"] for doc in docs]
        corpus = np.zeros((len(docs), width))
        for saved in self.source.values():
            if "retrieval_query" not in saved:
                continue
            axis = self.queries.index(saved["retrieval_query"])
            for index, candidate in enumerate(saved["candidates"]):
                position = by_id[candidate["id"]]
                assert candidate["text"] == docs[position]["text"]
                corpus[position, axis] = (15 - index) / 100
        corpus[:, -1] = np.sqrt(1 - np.sum(corpus[:, :-1] ** 2, axis=1))
        record.update(read(self.fixture / "run.json").get("filing_embeddings", {}))
        return corpus

    def invoke(self, model, effort, budget, schema, prompt, payload, record):
        phase = "final" if schema is app.EvidenceAnswer else "sol" if model == app.SOL else "mini"
        matches = [(qid, data) for qid, data in self.source.items() if data.get(phase + "_input") == payload]
        assert len(matches) == 1, (phase, "production model input differs from saved replay")
        qid, stored = matches[0]
        self.calls.append((phase, qid))
        answer = stored[phase]
        record.update({k: copy.deepcopy(v) for k,v in answer.items() if k != "parsed"})
        return copy.deepcopy(answer["parsed"]) if "parsed" in answer else json.loads(answer["raw"])


@pytest.mark.parametrize(("ticker", "mode"), [
    ("SBUX", "saved"), ("PEP", "saved"), ("KO", "saved"), ("KO", "no_signal"), ("PEP", "missing"),
])
def test_official_graph_replays_cli(monkeypatch, tmp_path, ticker, mode):
    fixture = RUNS[ticker]
    if not fixture.is_dir():
        pytest.skip("Saved SEC/model acceptance artifacts unavailable")
    replay = Replay(fixture, mode)
    monkeypatch.setenv("SEC_USER_AGENT", "offline-replay")
    monkeypatch.setattr(app, "urlopen", replay.open_url)
    monkeypatch.setattr(one_click, "urlopen", replay.open_url)
    monkeypatch.setattr(app, "OpenAI", lambda **kwargs: object())
    monkeypatch.setattr(app, "embed", replay.embed)
    monkeypatch.setattr(app, "invoke", replay.invoke)
    if mode == "no_signal":
        screening = app.screen_with_details
        def no_trigger(*args):
            result = screening(*args)
            for signal in result["signals"]:
                if signal["status"] == "triggered":
                    signal["status"] = "not_triggered"
            return result
        monkeypatch.setattr(app, "screen_with_details", no_trigger)

    calls = []
    for use_graph in (False, True):
        output = tmp_path / ("graph" if use_graph else "cli")
        replay.output = output
        replay.calls.clear()
        def child(command, **kwargs):
            if use_graph:
                assert Path(command[1]).name == "run_s3_graph.py"
                run_s3_graph.main(command[2:])
            else:
                app.main(command[2:])
            return type("Result", (), {"returncode": 0})()
        monkeypatch.setattr(sys, "argv", ["run_s3_one_click.py", ticker, "--output", str(output)])
        monkeypatch.setattr(one_click.subprocess, "run", child)
        one_click.main()
        calls.append(list(replay.calls))
    assert calls[0] == calls[1]
    cli, graph = tmp_path / "cli", tmp_path / "graph"
    for name in ("screening.json", "selection.json", "structured.json", "fiscal-metadata.json"):
        assert stable(read(cli / name)) == stable(read(graph / name)), name
    assert (cli / "report.md").read_bytes() == (graph / "report.md").read_bytes()
    for path in cli.glob("Q_*.json"):
        assert stable(read(path)) == stable(read(graph / path.name)), path.name
        if mode == "saved":
            assert stable(read(path)) == stable(replay.source[path.stem]), path.name
    trace = read(graph / "workflow-trace.json")
    assert trace["company_nodes"][-1] == "report_composer"
    assert (graph / "composer/investigation-report.md").exists()
    if mode == "saved":
        assert sum(call[0] == "index" for call in calls[1]) == 1
        for item in trace["questions"]:
            q = read(graph / (item["question_id"] + ".json"))
            nodes = item["nodes"]
            assert nodes[0] == "r1" and nodes[-1] == "question_result"
            assert ("sol" in nodes) == ("sol" in q)
            assert ("final_answer" in nodes) == ("final" in q)
            if item["question_id"] == "Q_OCF_003":
                assert nodes == ["r1", "objective_reconciliation", "question_result"]
            if item["question_id"] in {"Q_CA_001", "Q_CL_001"}:
                assert "mini" not in nodes
    else:
        assert calls == [[], []]
        assert trace["questions"] == []
        assert "document_index_preparation" not in trace["company_nodes"]
