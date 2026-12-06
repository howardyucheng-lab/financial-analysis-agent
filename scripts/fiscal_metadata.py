"""Fiscal year metadata derived from annual filing cover iXBRL."""
import re
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

TAGS = ("DocumentFiscalYearFocus", "DocumentPeriodEndDate", "DocumentFiscalPeriodFocus")

def cover(html, source_url):
    soup = BeautifulSoup(html, "html.parser")
    fields = {}
    for tag in TAGS:
        matches = soup.find_all(attrs={"name": re.compile(r"^dei:" + tag + r"$", re.I)})
        values = { " ".join(n.get_text(" ", strip=True).replace("\xa0", " ").split())
                   for n in matches if n.get_text(strip=True) }
        if len(values) != 1:
            raise ValueError(f"Missing or ambiguous {tag}")
        fields[tag] = values.pop()
    date_text = re.sub(r"\s+,", ",", fields["DocumentPeriodEndDate"]).replace(".", "")
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            end = datetime.strptime(date_text, fmt).date().isoformat()
            break
        except ValueError:
            continue
    else:
        raise ValueError("Unrecognized DocumentPeriodEndDate")
    if fields["DocumentFiscalPeriodFocus"].upper() != "FY":
        raise ValueError("Filing is not an annual fiscal period")
    if not re.fullmatch(r"\d{4}", fields["DocumentFiscalYearFocus"]):
        raise ValueError("Invalid DocumentFiscalYearFocus")
    return {"fiscal_year": int(fields["DocumentFiscalYearFocus"]), "period_end": end,
            "fiscal_period": "FY", "status": "verified",
            "source_url": source_url, "source_fields": fields}

def select_prior(submissions, prior_end, filed):
    recent = submissions["filings"]["recent"]
    candidates = []
    for i, form in enumerate(recent["form"]):
        if form in ("10-K", "10-K/A") and recent["reportDate"][i] == prior_end and recent["filingDate"][i] <= filed:
            candidates.append({k: recent[k][i] for k in ("form", "reportDate", "filingDate", "accessionNumber", "primaryDocument")})
    return sorted(candidates, key=lambda x: (x["filingDate"], x["accessionNumber"]), reverse=True)

def resolve(current, previous, current_end, prior_end, manual_fy=None, manual_prior_fy=None):
    results = {}
    for key, data, end, manual in (("target", current, current_end, manual_fy),
                                   ("prior", previous, prior_end, manual_prior_fy)):
        if data and data["period_end"] != end:
            raise ValueError(f"{key} filing period end mismatch")
        if data and manual is not None and data["fiscal_year"] != manual:
            raise ValueError(f"{key} fiscal year conflicts with filing")
        results[key] = data if data else {"fiscal_year": manual, "period_end": end,
            "fiscal_period": None, "status": "unverified" if manual is not None else "unavailable",
            "source_url": None, "source_fields": None}
    return results
