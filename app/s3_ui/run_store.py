"""Read one S3 run folder into the data the pages show.

Works on a Cached Demo folder (app/demo-data/<TICKER>/) and, later, on a Live run folder written
by the one-click
entry point. Only reads files; never imports the engine and never writes into the run folder.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import passage_links
from .runtime_check import file_sha256 as runtime_check_sha

APP = Path(__file__).resolve().parents[1]
DEMO_DIR = APP / "demo-data"
SCRIPTS = APP.parent / "scripts"


class RunDataError(Exception):
    """A required engine output is missing or unreadable."""


@dataclass
class RunView:
    folder: Path
    ticker: str
    company: str
    filing: dict
    fiscal: dict
    signals: dict[str, dict]
    signal_order: list[str]
    counts: dict
    questions: list[dict]
    trace: dict
    links: dict[str, dict]
    selected_facts: list[dict] = field(default_factory=list)
    passages: dict[str, dict] = field(default_factory=dict)
    run_id: str = ""
    report_sha256: str = ""
    presentation: dict = field(default_factory=dict)  # four-category data; {} when not available

    def question(self, question_id: str) -> dict | None:
        return next((q for q in self.questions if q["question_id"] == question_id), None)

    def link_for(self, evidence_id: str | None) -> str:
        entry = self.links.get(evidence_id or "") or {}
        return entry.get("url") or self.filing.get("source_url") or ""

    def passage(self, evidence_id: str | None) -> dict | None:
        """Full saved passage text (from Q_*.json candidates), readable without the SEC filing."""
        return self.passages.get(evidence_id or "")

    def periods(self) -> tuple[str, str]:
        target, prior = self.fiscal.get("target") or {}, self.fiscal.get("prior") or {}
        return (
            f"FY{target.get('fiscal_year')}"
            if target.get("fiscal_year")
            else "Target period unknown",
            f"FY{prior.get('fiscal_year')}" if prior.get("fiscal_year") else "Prior period unknown",
        )

    def fact_source(self, name: str, fiscal_year: int | None) -> str | None:
        for signal in self.signals.values():
            for src in signal.get("sources") or []:
                if src.get("name") == name and src.get("fiscal_year") == fiscal_year:
                    return src.get("source_url")
        return None


def _read(folder: Path, name: str, required: bool = True):
    path = folder / name
    if not path.is_file():
        if required:
            raise RunDataError(f"{name} is missing from the run folder.")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise RunDataError(f"{name} is not valid JSON ({exc.msg}).") from exc


def _passages(folder: Path) -> dict[str, dict]:
    """Retrieved passages saved by the engine: id -> text and section, for offline reading."""
    out: dict[str, dict] = {}
    for path in sorted(folder.glob("Q_*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for cand in record.get("candidates") or []:
            if cand.get("id") and cand.get("text") and cand["id"] not in out:
                out[cand["id"]] = {
                    "text": cand["text"],
                    "section_path": cand.get("section_path") or [],
                }
    return out


def report_hash(folder: Path) -> str:
    path = Path(folder) / "composer/investigation-report.json"
    return runtime_check_sha(path)


def _presentation(folder: Path, report_sha: str) -> dict:
    """composer/presentation.json, only if it was built from this exact report with the rules that
    are installed now. Never an error: without it the pages show the classic view."""
    try:
        path = folder / "composer/presentation.json"
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    known = isinstance(data, dict) and data.get("presentation_version") == 2
    if not known or data.get("report_sha256") != report_sha:
        return {}
    return data if _rules_are_current(data.get("rule_files")) else {}


def _rules_are_current(files) -> bool:
    """A decision made with other rule files is not shown: the rules may have become stricter."""
    try:
        return bool(files) and all(
            runtime_check_sha(SCRIPTS / n) == sha for n, sha in files.items()
        )
    except (AttributeError, OSError, TypeError):
        return False


def load_run(folder: Path, run_id: str = "") -> RunView:
    folder = Path(folder)
    report = _read(folder, "composer/investigation-report.json")
    screening = _read(folder, "screening.json")
    trace = _read(folder, "workflow-trace.json", required=False)
    fiscal = report.get("fiscal_metadata") or _read(folder, "fiscal-metadata.json", required=False)
    signals_list = (screening.get("screening") or {}).get("signals") or []
    facts = screening.get("selected_facts") or []
    ticker = report.get("ticker") or (screening.get("screening") or {}).get("ticker") or folder.name
    company = next((f.get("company") for f in facts if f.get("company")), ticker)
    saved_links = _read(folder, "ui-links.json", required=False)
    links = saved_links.get("links") or {}
    if not links:
        filing_html = folder / f"{ticker}.html"
        if filing_html.is_file():
            links = passage_links.passage_links(
                report, filing_html.read_text(encoding="utf-8", errors="replace")
            )
    return RunView(
        folder=folder,
        ticker=ticker,
        company=company,
        filing=report.get("filing") or {},
        fiscal=fiscal,
        signals={s["name"]: s for s in signals_list},
        signal_order=[s["name"] for s in signals_list],
        counts=(screening.get("screening") or {}).get("counts") or {},
        questions=report.get("questions") or [],
        trace=trace,
        links=links,
        selected_facts=facts,
        passages=_passages(folder),
        run_id=run_id or folder.name,
        report_sha256=report_hash(folder),
        presentation=_presentation(folder, report_hash(folder)),
    )


def load_catalog(demo_dir: Path | None = None) -> list[dict]:
    path = (demo_dir or DEMO_DIR) / "catalog.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8")).get("runs") or []


def demo_entry(run_id: str, demo_dir: Path | None = None) -> dict | None:
    return next((e for e in load_catalog(demo_dir) if e["run_id"] == run_id), None)


def load_demo(run_id: str, demo_dir: Path | None = None) -> RunView:
    demo_dir = demo_dir or DEMO_DIR
    if not demo_entry(run_id, demo_dir):
        raise RunDataError(f"{run_id} is not in the Cached Demo catalog.")
    return load_run(demo_dir / run_id, run_id)


def key_figures(run: RunView) -> list[dict]:
    """Overview key figures, taken from screening signal values (no new financial calculation).

    Amount rows carry a % change computed by dividing the two verified values (noted in the UI);
    margin and
    ratio rows carry the engine's own change value where the signal has one.
    """
    s = run.signals
    rows: list[dict] = []

    def add(
        label, signal, prev_key, cur_key, kind, source_name=None, change_key=None, change_kind=None
    ):
        values = (s.get(signal) or {}).get("values") or {}
        prev, cur = values.get(prev_key) if prev_key else None, values.get(cur_key)
        row = {
            "label": label,
            "signal": signal,
            "previous": prev,
            "current": cur,
            "kind": kind,
            "change": None,
            "change_kind": None,
            "change_note": None,
            "sources": {},
        }
        if change_key and values.get(change_key) is not None:
            row["change"], row["change_kind"] = values[change_key], change_kind
        elif kind == "usd" and prev not in (None, 0) and cur is not None:
            row["change"], row["change_kind"] = (cur - prev) / abs(prev), "rel_pct"
            row["change_note"] = "computed in the UI from the two verified values"
        if source_name:
            years = run.fiscal or {}
            for period in ("prior", "target"):
                fy = (years.get(period) or {}).get("fiscal_year")
                row["sources"][period] = run.fact_source(source_name, fy)
        if signal not in s:
            row["missing"] = ["signal not in screening output"]
        else:
            row["missing"] = (s[signal].get("missing") or []) if prev is None or cur is None else []
        rows.append(row)

    add(
        "Revenue",
        "revenue_profit_divergence",
        "previous_revenue",
        "current_revenue",
        "usd",
        "revenue",
    )
    add(
        "Operating income",
        "revenue_profit_divergence",
        "previous_operating_income",
        "current_operating_income",
        "usd",
        "operating_income",
    )
    add(
        "Net income",
        "revenue_profit_divergence",
        "previous_net_income",
        "current_net_income",
        "usd",
        "net_income",
    )
    add(
        "Operating cash flow",
        "income_cash_flow_divergence",
        "previous_cash",
        "current_cash",
        "usd",
        "operating_cash_flow",
    )
    add(
        "Operating margin",
        "operating_margin_deterioration",
        "previous_margin",
        "current_margin",
        "fraction_pct",
        change_key="margin_change",
        change_kind="pp",
    )
    add(
        "Net margin",
        "net_margin_deterioration",
        "previous_margin",
        "current_margin",
        "fraction_pct",
        change_key="margin_change",
        change_kind="pp",
    )
    add(
        "Current ratio",
        "current_ratio_deterioration",
        "previous_ratio",
        "current_ratio",
        "ratio_x",
        change_key="ratio_change",
        change_kind="ratio_x",
    )
    return rows


def question_status_counts(run: RunView) -> dict[str, int]:
    counts: dict[str, int] = {}
    for q in run.questions:
        counts[q.get("display_status") or "Unknown"] = (
            counts.get(q.get("display_status") or "Unknown", 0) + 1
        )
    return counts
