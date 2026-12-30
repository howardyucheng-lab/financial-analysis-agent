"""A chart carries its own data. With named data sets a chart stays empty after a visitor moves from
one question to another (Streamlit: "Unrecognized data set")."""

import json

import pytest
from s3_ui import charts, run_store
from streamlit.testing.v1 import AppTest

RUNS = [e["run_id"] for e in run_store.load_catalog()]


def _marks(node, data=None):
    """Every mark of a spec with the rows it can see."""
    data = node.get("data", data)
    if "mark" in node:
        yield node, data
    for layer in node.get("layer", []):
        yield from _marks(layer, data)


@pytest.mark.parametrize("run_id", RUNS)
def test_every_chart_carries_its_data_and_keeps_the_values(run_id):
    run = run_store.load_demo(run_id)
    drawn = 0
    for signal in run.signals.values():
        chart = charts.signal_chart(signal, "FY1", "FY2")
        if chart is None:
            continue
        drawn += 1
        named, spec = chart.to_dict(), charts.inline_spec(chart)
        assert "datasets" not in spec and "data" not in spec and '"name"' not in json.dumps(spec)
        before, after = list(_marks(named)), list(_marks(spec))
        assert [m["mark"] for m, _ in before] == [m["mark"] for m, _ in after]
        assert [named["datasets"][d["name"]] for _, d in before] == [d["values"] for _, d in after]
        assert [m["encoding"] for m, _ in before] == [m["encoding"] for m, _ in after]
    assert drawn


def _page(run_id, question):
    import streamlit as st
    from s3_ui import shell
    from s3_ui.pages import investigation

    st.query_params.update({"run": run_id, "q": question})
    investigation.render(shell.context())


def test_the_page_sends_no_named_data(monkeypatch):
    monkeypatch.setenv("S3_REVIEW_WRITES", "session")
    at = AppTest.from_function(_page, args=("SBUX-2d77e3b4", "Q_OPI_001"), default_timeout=60).run()
    found = at.get("arrow_vega_lite_chart")
    assert len(found) == 2 and not at.exception
    for chart in found:
        assert not chart.proto.datasets and not chart.proto.data.data
        assert '"values"' in chart.proto.spec
