"""Decide again, with the rules of the current engine, every passage that a saved run accepted as an explanation.

A saved run keeps the decision of the day it was made. Rules added later (accounting basis, metric, scope, year) never ran on it,
so a saved authorization is a claim to be confirmed, not a fact. This module hands the saved model output and the saved passages to
the engine's own functions (question_mini, question_sol, question_authorization) and returns their answer. It contains no rule of
its own. The caller may only take an authorization away because of it, never add one. No model call, no network, no file is changed.
"""
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
# The files that decide what may be shown as an explanation. A four-category file made with other versions of them is not used.
RULE_FILES = ("run_s3_mvp.py", "s3_accounting_basis.py", "s3_authorization_recheck.py", "s3_components/measure_check.py", "s3_components/routing_rules.py", "s3_components/verified_rows.py",
              "s3_context_expansion.py", "s3_metric_alignment.py", "s3_presentation.py", "s3_scope.py")
NET_INCOME = {"Q_NET_001", "Q_NPM_001"}


def rule_files():
    return {name: hashlib.sha256((HERE / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for name in RULE_FILES}


def accepted(question, record):
    """Passages the saved report uses as an explanation. Amounts cited from tables are not passages."""
    known = {c.get("id") for c in record.get("candidates") or []}
    return list(dict.fromkeys(s["id"] for e in question["authorized_explanations"] for s in e["sources"] if s["id"] in known))


def recheck(folder, report, records):
    """{question id: {"error": None or why it could not be decided again, "passages": {id: [{"role", "reason", "quote"}]}}},
    for the questions with an accepted passage. Any failure means "not confirmed"."""
    wanted = {q["question_id"]: q for q in report["questions"] if accepted(q, records.get(q["question_id"]) or {})}
    if not wanted:
        return {}
    try:
        filing = _Filing(Path(folder), report)
    except Exception as error:  # noqa: BLE001 - whatever is missing or damaged, the saved decision stays unconfirmed
        return {qid: {"error": f"the saved filing could not be prepared ({type(error).__name__})", "passages": {}} for qid in wanted}
    out = {}
    for qid, question in wanted.items():
        try:
            out[qid] = {"error": None, "passages": filing.decide(question, records[qid])}
        except Exception as error:  # noqa: BLE001
            out[qid] = {"error": f"the saved record lacks data that the current checks need ({type(error).__name__}: {error})", "passages": {}}
    return out


class _Filing:
    measure_scope = None  # read only with S3_MEASURE_CHECK=on

    def __init__(self, folder, report):
        import run_s3_mvp as engine
        from s3_scope import filing_scope_definitions
        self.engine, self.folder, self.ticker = engine, folder, report["ticker"]
        self.page = folder / f"{self.ticker}.html"
        html = self.page.read_text(encoding="utf-8-sig")
        self.settings = self._read("settings.json")
        self.docs = engine.paragraphs(html, self._read("structured.json").get("filing") or report["filing"])
        self.by_id = {d["id"]: d for d in self.docs}
        self.definitions = filing_scope_definitions(html)
        if engine.measure_check.switched_on():
            self.measure_scope = engine.measure_check.filing_scope(html)
        self._basis = None

    def _read(self, name):
        path = self.folder / name
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    def basis(self):
        """The income statement read again, with the statement fallback if the run used it for this statement."""
        if self._basis is None:
            from bs4 import BeautifulSoup
            from s3_components import statement_fallback, verified_rows
            soup, s = BeautifulSoup(self.page.read_bytes(), "html.parser"), self.settings
            read = lambda: self.engine.income_statement_basis(soup, s["cik"], [s["prior"], s["current"]], verified_rows)  # noqa: E731
            if "income" in (self._read("statement-fallback.json").get("used") or {}):
                with statement_fallback.active(verified_rows, self.page, SimpleNamespace(**s)):
                    self._basis = read()
            else:
                self._basis = read()
        return self._basis

    def decide(self, question, record):
        from s3_scope import investigation_scope
        engine, qid = self.engine, question["question_id"]
        candidates = copy.deepcopy(record["candidates"])
        for c in candidates:
            now = self.by_id.get(c.get("id"))
            if now and now["text"] == c["text"]:
                c["section_path"] = now["section_path"]
            else:
                c["changed"] = True
        saved = {name: (record.get(name) or {}).get("parsed") for name in ("mini", "sol")}
        ctx = SimpleNamespace(
            qid=qid, candidates=candidates, docs=self.docs, rec={}, causes={}, links=[], status="unresolved", reason="", descriptions="", inputs={"passages": []},
            company={"income_statement_basis": self.basis() if qid in NET_INCOME else None, "measure_scope": self.measure_scope}, scope_definitions=self.definitions,
            target_scope=investigation_scope({"question": question["question"]}, self.definitions),
            args=SimpleNamespace(fiscal_metadata=record.get("fiscal_metadata") or self._read("fiscal-metadata.json")))
        original = engine.invoke
        engine.invoke = lambda model, *_: copy.deepcopy(saved["sol" if model == engine.SOL else "mini"])  # the saved answer, never a call
        try:
            engine.question_mini(ctx)
            if saved["sol"]:
                engine.question_sol(ctx)
                ctx.rec["sol_input"] = record.get("sol_input") or {}  # what the saved answer was given for, not what would be asked today
            engine.question_authorization(ctx)
        finally:
            engine.invoke = original
        changed, out = {c.get("id") for c in candidates if c.get("changed")}, {}
        for row in ctx.rec["scope_authorization"]:
            role, reason = (None, "text_changed") if row["id"] in changed else (row["role"], row["reason"])
            out.setdefault(row["id"], []).append({"role": role, "reason": reason, "quote": row["quote"]})
        for identity in ctx.rec.get("prior_period_excluded_evidence") or []:
            out.setdefault(identity, []).append({"role": None, "reason": "earlier_year_only", "quote": None})
        return out
