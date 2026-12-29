"""Layer 1, approach A: when the engine finds no unique statement table, a separate reader may point to one.

It supplies a table position and nothing else; every value is still read and verified by the engine's own checks.
The position is used only if SEC Company Facts confirms the table: without a Company Facts value the engine checks a row
against the same table again, which cannot show that the wrong table was chosen.
Off unless S3_STATEMENT_FALLBACK=on. If the reader refuses, fails, times out or disagrees with the engine's candidates,
the engine continues exactly as without it.

verified_rows.py must stay verbatim (tests/test_s3_components_equivalence.py), so its find_statements is replaced only while
company_validation runs: that is where every statement lookup of a run happens. A run is one process (the CLI), so the
temporary replacement is never shared between runs. The reader runs in its own process so that it can be stopped.
"""
import functools
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .statement_reader import CORE

SWITCH = "S3_STATEMENT_FALLBACK"
RECORD = "statement-fallback.json"
READER = Path(__file__).with_name("statement_reader.py")
TIMEOUT_SECONDS = 60


def enabled():
    """Only the exact value "on" enables the fallback."""
    return os.getenv(SWITCH, "").strip().lower() == "on"


def locate(html_path, reader=READER, timeout=TIMEOUT_SECONDS):
    """The reader's answer, or {"error": reason}. Never raises."""
    try:
        done = subprocess.run([sys.executable, str(reader), str(html_path)], capture_output=True, timeout=timeout,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if done.returncode:
            return {"error": "reader_failed"}
        answer = json.loads(done.stdout)
        statements = answer["statements"]
        valid = (type(answer["table_count"]) is int and set(statements) <= set(CORE)
                 and all(type(n) is int and n > 0 for n in statements.values())
                 and not (answer["refused"] and statements))
        return answer if valid else {"error": "reader_answer_invalid"}
    except subprocess.TimeoutExpired:
        return {"error": "reader_timeout"}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {"error": "reader_answer_invalid"}


def _same_table(tables, kind, number):
    """The numbered table in the engine's own parse, if it is a visible top-level table with the statement's core lines."""
    if number > len(tables):
        return None
    table = tables[number - 1]
    names = {tag.get("name", "").split(":")[-1] for tag in table.find_all("ix:nonfraction")}
    hidden = table.find_parent(["table", "ix:hidden", "ix:header"])
    return None if hidden or not all(names & group for group in CORE[kind]) else table


def company_facts(html_path, cik):
    """The us-gaap part of the Company Facts file saved next to the filing; empty if it is missing or not usable."""
    try:
        data = json.loads(Path(html_path).with_suffix(".json").read_bytes())
        return data["facts"]["us-gaap"] if data["cik"] == cik else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def confirmed(structured, gaap, filing, soup, kind, table):
    """True if Company Facts, for this very filing, has the table's core lines in both years and contradicts no amount."""
    contexts, agreed = structured.read_contexts(soup, filing.cik), set()
    for tag in table.find_all("ix:nonfraction"):
        name, period = structured.concept(tag), contexts.get(tag.get("contextref"))
        if not name or not period or period[1] not in (filing.prior, filing.current):
            continue
        reported = {Decimal(str(f["val"])) for unit in gaap.get(name, {}).get("units", {}).values() for f in unit
                    if f.get("accn") == filing.accession and f.get("form") == "10-K" and f.get("filed") == filing.filed
                    and f.get("start") == period[0] and f.get("end") == period[1]}
        if not reported:
            continue
        try:
            amount = Decimal(structured.normalized(tag).replace(",", "").replace(" ", "")).scaleb(int(tag.get("scale") or 0))
        except (InvalidOperation, ValueError):
            continue  # a dash or words: neither agreement nor contradiction
        if (-amount if tag.get("sign") == "-" else amount) not in reported:
            return False
        agreed.add((name, period[1]))
    return all(any((name, end) in agreed for name in group) for group in CORE[kind] for end in (filing.prior, filing.current))


def choose(original, answer, record, soup, confirm):
    """find_statements with the fallback: the engine's unique table always wins, then one position from the reader."""
    unique, matches = original(soup)
    pending = {k: n for k, n in (answer.get("statements") or {}).items() if len(matches[k]) != 1}
    if not pending:
        return unique, matches
    tables = soup.find_all("table")
    if len(tables) != answer["table_count"]:
        record["not_used"] = {k: "table_numbering_differs" for k in pending}
        return unique, matches
    for kind, number in pending.items():
        if matches[kind] and number not in matches[kind]:
            record["not_used"][kind] = "not_among_engine_candidates"
            continue
        table = _same_table(tables, kind, number)
        if table is None:
            record["not_used"][kind] = "table_does_not_match"
            continue
        if not confirm(soup, kind, table):
            record["not_used"][kind] = "not_confirmed_by_company_facts"
            continue
        record["used"][kind] = {"table": number, "engine_candidates": list(matches[kind])}
        matches = {**matches, kind: [number]}
        unique = {**unique, kind: (number, table)}
    return unique, matches


@contextmanager
def active(structured, html_path, filing):
    """Replace structured.find_statements inside the block; yields the record of what was used.
    `filing` has cik, accession, filed, current and prior, as in the run's settings."""
    answer, gaap = locate(html_path), company_facts(html_path, filing.cik)
    record = {"switch": "on", "reader": {k: answer.get(k) for k in ("refused", "error", "status")}, "used": {}, "not_used": {}}
    original = structured.find_statements
    structured.find_statements = lambda soup: choose(
        original, answer, record, soup, functools.partial(confirmed, structured, gaap, filing))
    try:
        yield record
    finally:
        structured.find_statements = original


def applied(structured):
    """Decorator for company_validation(ctx). With the switch off the function runs untouched and nothing is written."""
    def wrap(function):
        @functools.wraps(function)
        def run(ctx):
            if not enabled():
                return function(ctx)
            with active(structured, Path(ctx.out) / f"{ctx.args.ticker}.html", ctx.args) as record:
                try:
                    return function(ctx)
                finally:
                    (Path(ctx.out) / RECORD).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        return run
    return wrap
