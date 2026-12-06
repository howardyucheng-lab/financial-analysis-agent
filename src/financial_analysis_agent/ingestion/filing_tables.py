"""Convert simple annual inline-XBRL financial tables to passage records."""

import re
from datetime import datetime

from bs4 import BeautifulSoup


def _text(element):
    return " ".join(element.get_text(" ", strip=True).split())


def _columns(row):
    position = 0
    for cell in row.find_all(["td", "th"], recursive=False):
        span = int(cell.get("colspan", 1))
        if span < 1 or cell.get("rowspan", "1") != "1":
            raise ValueError("Unsupported cell span")
        yield cell, range(position, position + span)
        position += span


def extract_financial_tables(html, filing):
    """Return safe chunks and original tables requiring review."""
    soup = BeautifulSoup(html, "html.parser")
    contexts = {}
    for context in soup.find_all("xbrli:context"):
        end = context.find("xbrli:enddate") or context.find("xbrli:instant")
        if end and context.get("id") and not context.find(["xbrldi:explicitmember", "xbrldi:typedmember"]):
            contexts[context["id"]] = _text(end)
    usd_units = set()
    for unit in soup.find_all("xbrli:unit"):
        measures = unit.find_all("xbrli:measure")
        if len(measures) == 1 and _text(measures[0]).lower() == "iso4217:usd":
            usd_units.add(unit.get("id"))

    chunks, pending = [], []
    for index, table in enumerate(soup.find_all("table"), 1):
        if table.find_parent(["table", "ix:hidden", "ix:header"]):
            continue
        table_id = f"{filing['accession']}-t{index:04d}"
        caption = table.find("caption", recursive=False)
        prior = [_text(tag) for tag in table.find_all_previous(["div", "p"], limit=8)
                 if not tag.find(["table", "div", "p"]) and not tag.find_parent("table")]
        title = _text(caption) if caption else next(
            (value for value in prior if re.match(r"CONSOLIDATED (STATEMENTS? OF|BALANCE SHEETS)", value, re.I)), "")
        scale = None
        for value in [title, *prior]:
            match = re.fullmatch(
                r"\(in (millions|thousands)(?:, except per share data)?\)", value, re.I
            )
            if match:
                scale = {"millions": "6", "thousands": "3"}[match[1].lower()]
                break
        record = {**filing, "table_id": table_id, "table_title": title,
                  "locator": f"HTML table {index}" + (f" / {title}" if title else "")}
        rows = table.find_all("tr")
        headers = {}
        failures = []
        if not title:
            failures.append("Missing supported table title")
        if not scale:
            failures.append("Unrecognized table unit declaration")
        if table.find("table"):
            failures.append("Nested table")
        if not failures:
            section = ""
            for row_index, row in enumerate(rows, 1):
                try:
                    cells = list(_columns(row))
                    for cell, cols in cells:
                        value = _text(cell)
                        if re.fullmatch(r"[A-Za-z]{3,9} \d{1,2}, \d{4}", value):
                            fmt = "%b %d, %Y" if len(value.split()[0]) == 3 else "%B %d, %Y"
                            date = datetime.strptime(value, fmt).date().isoformat()
                            headers.update((col, date) for col in cols)
                    label = _text(cells[0][0]) if cells else ""
                    if not row.find("ix:nonfraction"):
                        if label.endswith(":"):
                            section = label.rstrip(":")
                        continue
                    if not label or not headers or cells[0][0].find("ix:nonfraction"):
                        raise ValueError("Missing row label or date columns")
                    values = []
                    for cell, cols in cells[1:]:
                        facts = cell.find_all("ix:nonfraction")
                        if not facts:
                            if _text(cell) not in {"", "$"}:
                                raise ValueError("Untagged or ambiguous value cell")
                            continue
                        fact = facts[0]
                        dates = {headers.get(col) for col in cols}
                        end = contexts.get(fact.get("contextref"))
                        amount = _text(fact)
                        if (len(facts) != 1 or not end or dates != {end}
                                or fact.get("unitref") not in usd_units
                                or fact.get("scale", "0") != scale
                                or not re.fullmatch(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?", amount)):
                            raise ValueError("Year, unit, scale or numeric format could not be verified")
                        if fact.get("sign") not in (None, "-"):
                            raise ValueError("Unsupported sign")
                        visible = _text(cell).replace(" ", "").lstrip("$")
                        # Inline XBRL can tag an outflow as a positive magnitude.
                        # The rendered statement supplies the presentation sign.
                        if visible not in {amount, f"({amount})", f"-{amount}"}:
                            raise ValueError("Visible value differs from tagged value")
                        negative = visible.startswith(("(", "-"))
                        values.append((end, "-" + amount if negative else amount))
                    if len(values) != len({d for d, _ in values}) or {d for d, _ in values} != set(headers.values()):
                        raise ValueError("Missing or duplicate periods")
                    unit = {"6": "USD millions", "3": "USD thousands"}[scale]
                    text = f"{title}. {section}. {label}: " + "; ".join(
                        f"period ended {date}: {amount} {unit}" for date, amount in values)
                    chunks.append({**record, "id": f"{table_id}-r{row_index:03d}", "text": text,
                                   "row_label": label, "period_values": dict(values), "unit": unit})
                except ValueError as error:
                    failures.append(f"Row {row_index}: {error}")
        if failures or not any(row["table_id"] == table_id for row in chunks):
            pending.append({**record, "status": "pending_review",
                            "reasons": failures or ["No confidently parsed rows"], "html": str(table)})
    return chunks, pending
