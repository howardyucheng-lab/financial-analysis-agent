"""Section 12.6 #5 (metadata completeness), 12.7 (passage links) and 9.4 (contrast)."""

import re

import pytest
from s3_ui import passage_links, run_store, theme
from s3_ui import presentation as p

QUESTIONS = {
    "Q_REV_001",
    "Q_INV_001",
    "Q_AR_001",
    "Q_OCF_001",
    "Q_OCF_003",
    "Q_OPM_001",
    "Q_OPI_001",
    "Q_NPM_001",
    "Q_NET_001",
    "Q_CA_001",
    "Q_CA_002",
    "Q_CL_001",
    "Q_CL_002",
    "Q_INT_001",
    "Q_DEBT_001",
}
RUN_IDS = [
    "MDLZ-da2f8ed9",
    "UNP-1c7a5f6b",
    "ORCL-1c7a5f6b",
    "SHW-bb9bd377",
    "SHW-1c7a5f6b",
    "VZ-bb9bd377",
    "VZ-1c7a5f6b",
]
TICKERS = ["MDLZ", "UNP", "ORCL", "SHW", "VZ"]


def test_the_display_texts_are_reviewed():
    """A change of these texts needs a new review: set the status back to draft until then."""
    for meta in (p.question_meta(), p.signal_meta()):
        assert (meta["status"], meta["reviewed_on"]) == (
            "reviewed_by_project_developer",
            "2026-12-30",
        )
    assert not p.metadata_is_draft()


def test_question_metadata_covers_15_questions():
    meta = p.question_meta()["questions"]
    assert set(meta) == QUESTIONS
    for qid, entry in meta.items():
        assert all(entry.get(k) for k in ("title", "lens", "why", "objective")), qid


def test_question_rationale_has_no_company_names_tickers_or_figures():
    names = set(TICKERS)
    for run_id in RUN_IDS:
        run = run_store.load_demo(run_id)
        names |= {
            w
            for w in re.findall(r"[A-Za-z]{4,}", run.company)
            if w.lower() not in {"corp", "company", "inc", "international", "communications"}
        }
    for qid, entry in p.question_meta()["questions"].items():
        text = " ".join(entry[k] for k in ("title", "why", "objective"))
        assert not re.search(r"\d", text), qid
        assert not [n for n in names if re.search(rf"\b{re.escape(n)}\b", text, re.I)], qid


def test_signal_metadata_covers_engine_signals():
    meta = p.signal_meta()["signals"]
    assert len(meta) == 13
    for run_id in RUN_IDS:
        assert set(run_store.load_demo(run_id).signal_order) == set(meta)


def test_every_selected_question_has_metadata():
    for run_id in RUN_IDS:
        for q in run_store.load_demo(run_id).questions:
            assert q["question_id"] in QUESTIONS


def test_missing_metadata_reads_not_available():
    assert p.rationale("Q_UNKNOWN")["why"] == "Not available"


def test_locate_grows_prefix_until_unique():
    html = (
        '<div id="a">Alpha beta gamma delta epsilon zeta eta theta one.</div>'
        '<div id="b">Alpha beta gamma delta epsilon zeta eta theta two three four five.</div>'
    )
    index = passage_links.filing_index(html)
    found = passage_links.locate(
        index, "Alpha beta gamma delta epsilon zeta eta theta two three four five."
    )
    assert found["located"] and found["anchor"] == "b"
    assert found["prefix"].split()[-1] in {"five.", "three", "four"}
    url = passage_links.build_url("https://example.test/f.htm", found)
    assert url.startswith("https://example.test/f.htm#b:~:text=Alpha%20beta")


def test_unlocatable_passage_links_to_filing_only():
    index = passage_links.filing_index("<p>same words here</p><p>same words here</p>")
    found = passage_links.locate(index, "same words here")
    assert not found["located"]
    assert (
        passage_links.build_url("https://example.test/f.htm", found) == "https://example.test/f.htm"
    )


def test_saved_links_are_unique_in_saved_10k():
    root = run_store.APP.parent / "docs/S3-simplified-mvp/experiments"
    checked, repeated = 0, []
    for entry in run_store.load_catalog():
        filing = root / entry["source_experiment"] / f"{entry['ticker']}.html"
        if not filing.is_file():
            pytest.skip("saved 10-K files (gitignored) are not present in this checkout")
        raw = filing.read_text(encoding="utf-8", errors="replace")
        text, _ids = passage_links.filing_index(raw)
        for evidence_id, link in run_store.load_demo(entry["run_id"]).links.items():
            if not link["located"]:  # no unique place: the link opens the filing itself
                repeated.append(evidence_id.rsplit("-", 1)[1])
                assert link["url"].endswith(".htm")
                continue
            assert text.count(link["prefix"]) == 1, evidence_id
            assert f'id="{link["anchor"]}"' in raw, evidence_id
            checked += 1
    assert repeated == ["p0498", "p0308"]  # Starbucks prints these two sentences twice
    assert checked == 75  # 45 for the ten earlier results; V1.2: SBUX 13, CSCO 10, NVDA 7


def test_palette_text_pairs_meet_aa():
    for fg, bg in theme.TEXT_PAIRS:
        ratio = theme.contrast(theme.PALETTE[fg], theme.PALETTE[bg])
        assert ratio >= 4.5, (fg, bg, round(ratio, 2))


def test_css_uses_palette_colours_only():
    allowed = {v.upper() for v in theme.PALETTE.values()}
    used = {c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}\b", theme.css())}
    assert used <= allowed, used - allowed
