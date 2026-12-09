"""Verify section paths without changing chunk identity or body."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_s3_mvp import paragraphs


def test_section_path_tracks_short_headings_and_clears_descendants():
    html = """
    <p>This standalone unlabelled paragraph has enough words for extraction.</p>
    <div><span style="font-weight:700">Item 7.</span><span style="font-weight:700">Management’s Discussion and Analysis</span></div>
    <div><b>LIQUIDITY AND CAPITAL RESOURCES</b></div>
    <div><b>First Segment</b></div>
    <p>First segment receipts increased and operating cash flows improved.</p>
    <div><b>Second Segment</b></div>
    <p>Second segment receipts decreased and operating cash flows declined.</p>
    <div><b>FINANCIAL CONDITION</b></div>
    <p>Cash reserves remained broadly consistent with the previous reporting year.</p>
    <div><b>Item 8. Financial Statements</b></div>
    <p>The accompanying notes are an integral part of these statements.</p>
    """
    chunks = paragraphs(html, {"accession": "test"})
    by_text = {row["text"]: row["section_path"] for row in chunks}
    assert by_text["This standalone unlabelled paragraph has enough words for extraction."] == []
    assert by_text["First segment receipts increased and operating cash flows improved."] == [
        "Item 7. MD&A", "LIQUIDITY AND CAPITAL RESOURCES", "First Segment"]
    assert by_text["Second segment receipts decreased and operating cash flows declined."] == [
        "Item 7. MD&A", "LIQUIDITY AND CAPITAL RESOURCES", "Second Segment"]
    assert by_text["Cash reserves remained broadly consistent with the previous reporting year."] == [
        "Item 7. MD&A", "FINANCIAL CONDITION"]
    assert by_text["The accompanying notes are an integral part of these statements."] == [
        "Item 8. Financial Statements"]
    assert [row["id"] for row in chunks] == [f"test-live-p{i:04d}" for i in range(1,6)]
