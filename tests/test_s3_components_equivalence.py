"""The production s3_components are the experiment modules the runtime used to load, unchanged in behaviour.

Checks: derived files match derive.py; every kept statement is AST-identical to its source; prompts, rules, schemas
and the question bank are identical; on saved filings the old and new parsers return the same statements and
contexts; the runtime imports with a different home directory and does not reference docs/ or Path.home().
"""
import ast
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "docs/S3-simplified-mvp/experiments"
sys.path.insert(0, str(ROOT / "scripts"))
from s3_components import QUESTION_BANK, evaluator_schema, numeric_assembly, routing_rules, semantic_review  # noqa: E402
from s3_components import verified_rows  # noqa: E402
from s3_components.final_rules import RULES  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


derive = load("s3_components_derive", EX / "s3-components-refactor/derive.py")


def test_package_matches_derivation_and_sources():
    for target, content in derive.expected().items():
        assert (ROOT / "scripts/s3_components" / target).read_text(encoding="utf-8").replace("\r\n", "\n") == content
    for target, spec in derive.SPECS.items():
        assert derive.kept_matches(target, derive.derive(*spec)[1]), target


def test_prompts_rules_and_question_bank_identical():
    def literal(path, name):
        tree = ast.parse((EX / path).read_text(encoding="utf-8"))
        return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    assert evaluator_schema.PROMPT == literal("stage6c-model-ab/run.py", "PROMPT")
    assert semantic_review.prompt == literal("stage6c-semantic-review/run.py", "prompt")
    assert RULES == literal("stage6c-final-output-refinement/run.py", "rules")
    norm = lambda b: b.replace(b"\r\n", b"\n")  # noqa: E731
    assert norm(QUESTION_BANK.read_bytes()) == norm((ROOT / "docs/S3-simplified-mvp/question-bank-s3-draft.json").read_bytes())


def test_structured_output_schemas_identical():
    # The original semantic-review module imports replay.guard from a fixed path; compare against its class source.
    src = (EX / "stage6c-semantic-review/run.py").read_text(encoding="utf-8")
    ns = {}
    exec(compile("from typing import Literal\nfrom pydantic import BaseModel\n" + "\n".join(
        ast.get_source_segment(src, n) for n in ast.parse(src).body
        if isinstance(n, ast.ClassDef)), "semantic_classes", "exec"), ns)
    assert semantic_review.Review.model_json_schema() == ns["Review"].model_json_schema()
    old = ast.parse((EX / "stage6c-model-ab/run.py").read_text(encoding="utf-8"))
    new = ast.parse(Path(evaluator_schema.__file__).read_text(encoding="utf-8"))
    pick = lambda t: [ast.dump(n) for n in t.body if isinstance(n, (ast.ClassDef, ast.Assign)) and not (  # noqa: E731
        isinstance(n, ast.Assign) and {getattr(x, "id", "") for x in n.targets} & {"root", "exp"})]
    assert pick(old) == pick(new)


def test_router_and_assembly_functions_identical():
    for module, source, names in ((routing_rules, "stage6c-router-holdout/frozen.py", {"flags", "objective", "norm"}),
                                  (numeric_assembly, "s3-stage6c-integration/stage6c_adapter.py", {"adapt", "numeric_summary"})):
        old = {n.name: ast.dump(n) for n in ast.parse((EX / source).read_text(encoding="utf-8")).body
               if isinstance(n, ast.FunctionDef)}
        new = {n.name: ast.dump(n) for n in ast.parse(Path(module.__file__).read_text(encoding="utf-8")).body
               if isinstance(n, ast.FunctionDef)}
        assert {k: new[k] for k in names} == {k: old[k] for k in names}


def saved_filings():
    out = []
    for structured_json in sorted(EX.glob("**/live-*/structured.json")):
        company = json.loads(structured_json.read_bytes())
        html = structured_json.parent / f"{company['filing']['ticker']}.html"
        if html.exists():
            out.append((html, company["cik"]))
    return out


def test_parser_output_identical_on_saved_filings():
    filings = saved_filings()
    if not filings:
        pytest.skip("Saved E2E filings unavailable")
    from bs4 import BeautifulSoup
    old = load("original_prototype", EX / "stage7-costco-holdout/prototype.py")
    for html, cik in filings:
        soup = BeautifulSoup(html.read_bytes(), "html.parser")
        o_statements, o_matches = old.find_statements(soup)
        n_statements, n_matches = verified_rows.find_statements(soup)
        assert o_matches == n_matches and {k: v[0] for k, v in o_statements.items()} == {k: v[0] for k, v in n_statements.items()}, html
        assert old.read_contexts(soup, cik) == verified_rows.read_contexts(soup, cik), html


def runtime_files():
    fp = json.loads((EX / "s3-components-refactor/candidate-fingerprint.json").read_bytes()) \
        if (EX / "s3-components-refactor/candidate-fingerprint.json").exists() else None
    if fp:
        return [p for p in fp["runtime_sha256"] if p.endswith(".py")]
    return [str(p.relative_to(ROOT)) for p in (ROOT / "scripts/s3_components").glob("*.py")]


# Old batch entry point: the runtime imports only PassageReview, RequirementEvaluation and unique_object from this
# file, never main(), whose fixed paths belong to the 2026-12-02 SBUX batch experiment.
UNREACHABLE = {"scripts/run_s3_full_selected_batch.py": "main"}


def test_runtime_does_not_reference_docs_or_home():
    for rel in runtime_files():
        source = (ROOT / rel).read_text(encoding="utf-8")
        skip = set()
        if rel in UNREACHABLE:
            fn = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == UNREACHABLE[rel])
            skip = set(range(fn.lineno, fn.end_lineno + 1))
        text = "\n".join(line for i, line in enumerate(source.splitlines(), 1)
                         if i not in skip and not line.lstrip().startswith("#"))  # comments name source paths
        assert "Path.home()" not in text, rel
        assert "docs/S3-simplified-mvp" not in text or rel.startswith("docs/"), rel


def test_runtime_imports_with_a_different_home(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path), "USERPROFILE": str(tmp_path), "OPENAI_API_KEY": "", "SEC_USER_AGENT": ""}
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import run_s3_mvp, run_s3_graph, run_s3_one_click; "
            "assert not any('experiments' in p for p in sys.path), sys.path; print('ok')")
    result = subprocess.run([sys.executable, "-c", code, str(ROOT / "scripts")], cwd=tmp_path, env=env,
                            capture_output=True, text=True, timeout=120)
    assert result.returncode == 0 and result.stdout.strip() == "ok", result.stderr[-2000:]
