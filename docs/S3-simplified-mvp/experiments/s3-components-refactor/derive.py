"""Derive scripts/s3_components/ from the seven experiment modules the S3 runtime used to load by file path.

Approved minimal refactor (release-v1/REFACTOR-PROPOSAL.zh-TW.md): code is copied verbatim; only experiment entry
points, unused Path.home() paths and the import that depended on them are dropped, and two sys.path imports become
package imports. `--check` verifies the committed package without writing; tests/test_s3_components_equivalence.py
runs the same comparison.

Usage (repo root): python docs/S3-simplified-mvp/experiments/s3-components-refactor/derive.py [--check]
"""
import ast
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EX = ROOT / "docs/S3-simplified-mvp/experiments"
PKG = ROOT / "scripts/s3_components"
BANK = ROOT / "docs/S3-simplified-mvp/question-bank-s3-draft.json"

# target: (source, dropped top-level names, replaced import statements {original source text: new text})
SPECS = {
    "verified_rows.py": ("stage7-costco-holdout/prototype.py", {"main", "__main__"}, {}),
    "table_merge.py": ("s3-stage6b-cross-company/stage6b_prototype.py", {"main", "__main__"}, {}),
    "numeric_assembly.py": ("s3-stage6c-integration/stage6c_adapter.py", {"main", "__main__"}, {
        'sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "s3-stage6b-cross-company"))': None,
        "from stage6b_prototype import merge": "from .table_merge import merge"}),
    "routing_rules.py": ("stage6c-router-holdout/frozen.py", {"e", "prior", "__main__"}, {}),
    "evaluator_schema.py": ("stage6c-model-ab/run.py", {"root", "exp", "cases", "main", "__main__"}, {
        'sys.path.insert(0, str(root / "scripts"))': None}),
    "semantic_review.py": ("stage6c-semantic-review/run.py", {"repo", "e", "job", "main", "score", "__main__"}, {
        'sys.path.insert(0,str(e/"stage6c-source-basis-replay"))': None, "from replay import guard": None}),
}
RULES_SOURCE = "stage6c-final-output-refinement/run.py"


def names(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return {node.name}
    if isinstance(node, ast.Assign):
        return {t.id for t in node.targets if isinstance(t, ast.Name)}
    if isinstance(node, ast.If) and ast.unparse(node.test) == "__name__ == '__main__'":
        return {"__main__"}
    return set()


def derive(source, dropped, replaced):
    text = (EX / source).read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    cut, kept, replaced_seen = {}, [], set()
    for node in tree.body:
        segment = ast.get_source_segment(text, node)
        if names(node) & dropped:
            cut[node.lineno] = (node.end_lineno, None)
        elif segment in replaced:
            replaced_seen.add(segment)
            cut[node.lineno] = (node.end_lineno, replaced[segment])
        else:
            kept.append(node)
    missing = (dropped - set().union(*map(names, tree.body))) | (set(replaced) - replaced_seen)
    assert not missing, f"{source}: not found {missing}"
    out, i = [], 1
    while i <= len(lines):
        if i in cut:
            end, new = cut[i]
            if new is not None:
                out.append(new + "\n")
            i = end + 1
        else:
            out.append(lines[i - 1])
            i += 1
    header = (f"# Derived verbatim from docs/S3-simplified-mvp/experiments/{source} by\n"
              f"# experiments/s3-components-refactor/derive.py. Dropped: {', '.join(sorted(dropped))}.\n")
    return header + "".join(out).rstrip("\n") + "\n", kept


def kept_matches(target, kept):
    """Every kept top-level statement of the source appears unchanged, in order, in the derived module."""
    new = [ast.dump(n) for n in ast.parse((PKG / target).read_text(encoding="utf-8")).body]
    old = [ast.dump(n) for n in kept]
    it = iter(new)
    return all(any(o == n for n in it) for o in old)


def rules():
    tree = ast.parse((EX / RULES_SOURCE).read_text(encoding="utf-8"))
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "rules" for t in n.targets))


def expected():
    files = {t: derive(*spec)[0] for t, spec in SPECS.items()}
    files["final_rules.py"] = (f"# The final-answer rules string from docs/S3-simplified-mvp/experiments/{RULES_SOURCE},\n"
                               "# which the runtime previously read with ast.literal_eval.\n"
                               f"RULES = {rules()!r}\n")
    files["__init__.py"] = ('"""Production S3 components formerly loaded from experiment folders (see derive.py)."""\n'
                            "from pathlib import Path\n\n"
                            'QUESTION_BANK = Path(__file__).resolve().parent / "data/question-bank-s3-draft.json"\n')
    return files


def main(check):
    files, bad = expected(), []
    for target, content in files.items():
        path = PKG / target
        if check:
            if not path.exists() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != content:
                bad.append(target)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    bank = PKG / "data/question-bank-s3-draft.json"
    if check:
        if bank.read_bytes().replace(b"\r\n", b"\n") != BANK.read_bytes().replace(b"\r\n", b"\n"):
            bad.append("data/question-bank-s3-draft.json")
    else:
        bank.parent.mkdir(exist_ok=True)
        shutil.copyfile(BANK, bank)
    for target, spec in SPECS.items():
        if not kept_matches(target, derive(*spec)[1]):
            bad.append(target + " (AST)")
    print("MISMATCH " + ", ".join(bad) if bad else f"ok: {len(files)} modules + question bank")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main("--check" in sys.argv)
