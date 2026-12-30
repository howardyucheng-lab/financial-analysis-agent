"""Altair charts for screening signals (UI/UX design 9.3 and 12.3).

White background, one baseline, no gridlines or legend, labels on the bars. Prior #A9C4E0, current
#0078D4,
threshold as an amber dashed rule. Values come from screening.json and are only scaled for display.
Returns None when a chart has no value to draw (the caller shows 'Not available' and the missing
list).
"""

from __future__ import annotations

import altair as alt
import pandas as pd

from . import presentation as p
from .theme import PALETTE


def _style(chart):
    return chart.configure_view(strokeWidth=0).configure_axis(
        grid=False,
        labelColor=PALETTE["text_secondary"],
        titleColor=PALETTE["text_secondary"],
        domainColor=PALETTE["border"],
        tickColor=PALETTE["border"],
        labelFont="Segoe UI",
        labelFontSize=12,
    )


def _bars(rows: list[dict], kind: str, threshold: float | None = None, zero_line: bool = False):
    df = pd.DataFrame(rows)
    df = df[df["value"].notna()]
    if df.empty:
        return None
    unit = p.unit_suffix(kind)
    base = alt.Chart(df)
    lo, hi = min(0.0, float(df["value"].min())), max(0.0, float(df["value"].max()))
    if threshold is not None:
        lo, hi = min(lo, threshold), max(hi, threshold)
    pad = (hi - lo) * 0.2 or 1.0
    scale = alt.Scale(domain=[lo - pad if lo < 0 else lo, hi + pad if hi > 0 else hi], nice=False)
    x = alt.X(
        "value:Q",
        title=unit or None,
        scale=scale,
        axis=alt.Axis(grid=False, ticks=False, labels=False),
    )
    y = alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=180))
    bars = base.mark_bar(size=18, cornerRadiusEnd=2).encode(
        x=x,
        y=y,
        color=alt.Color("colour:N", scale=None, legend=None),
        tooltip=[alt.Tooltip("label:N", title=""), alt.Tooltip("text:N", title=unit or "Value")],
    )
    labels = alt.layer(
        base.transform_filter("datum.value >= 0")
        .mark_text(align="left", dx=4, color=PALETTE["text"], fontSize=12)
        .encode(x=x, y=y, text="text:N"),
        base.transform_filter("datum.value < 0")
        .mark_text(align="right", dx=-4, color=PALETTE["text"], fontSize=12)
        .encode(x=x, y=y, text="text:N"),
    )
    layers = [bars, labels]
    if threshold is not None:
        layers.append(
            alt.Chart(pd.DataFrame({"t": [threshold]}))
            .mark_rule(color=PALETTE["warning"], strokeDash=[4, 3], size=1.5)
            .encode(x=alt.X("t:Q", scale=scale))
        )
    if zero_line:
        layers.append(
            alt.Chart(pd.DataFrame({"z": [0]}))
            .mark_rule(color=PALETTE["text_secondary"], size=1)
            .encode(x=alt.X("z:Q", scale=scale))
        )
    chart = alt.layer(*layers).properties(height=28 * len(df) + 36, background=PALETTE["surface"])
    return _style(chart)


def signal_chart(signal: dict, prior_label: str, target_label: str):
    meta = p.signal_meta()["signals"].get(signal["name"]) or {}
    values = signal.get("values") or {}
    chart = meta.get("chart")
    fields = meta.get("fields") or {}
    rule = signal.get("rule") or {}
    if chart == "two_period":
        rows = []
        for label, key, colour in (
            (prior_label, "previous", "chart_prior"),
            (target_label, "current", "chart_current"),
        ):
            name, kind = fields[key][:2]
            rows.append(
                {
                    "label": label,
                    "value": p.scaled(values.get(name), kind),
                    "text": p.fmt(values.get(name), kind),
                    "colour": PALETTE[colour],
                }
            )
        return _bars(rows, fields["current"][1])
    if chart == "current_vs_threshold":
        name, kind = fields["current"][:2]
        rows = [
            {
                "label": target_label,
                "value": p.scaled(values.get(name), kind),
                "text": p.fmt(values.get(name), kind),
                "colour": PALETTE["chart_current"],
            }
        ]
        return _bars(rows, kind, threshold=p.scaled(rule.get("threshold"), kind))
    if chart == "growth_comparison":
        rows = []
        for key, colour in (("a", "chart_current"), ("b", "chart_prior")):
            name, kind, label = fields[key]
            rows.append(
                {
                    "label": label,
                    "value": p.scaled(values.get(name), kind),
                    "text": p.fmt(values.get(name), kind, signed=True),
                    "colour": PALETTE[colour],
                }
            )
        return _bars(rows, "rel_pct", zero_line=True)
    if chart == "directional_pairs":
        rows = []
        for label, prev_key, cur_key, kind in meta.get("pairs") or []:
            for period, key, colour in (
                (prior_label, prev_key, "chart_prior"),
                (target_label, cur_key, "chart_current"),
            ):
                rows.append(
                    {
                        "label": f"{label} · {period}",
                        "value": p.scaled(values.get(key), kind),
                        "text": p.fmt(values.get(key), kind),
                        "colour": PALETTE[colour],
                    }
                )
        return _bars(rows, "usd", zero_line=True)
    return None


def inline_spec(chart) -> dict:
    """The chart as a Vega-Lite spec that carries its own data.

    With named data sets Streamlit changes the data of the chart that is already on the page. When a
    visitor moves to another question that update can fail ("Unrecognized data set"), and every
    later chart in that place stays empty. With the data inside the spec it draws a new chart.
    """
    spec = chart.to_dict()
    sets = spec.pop("datasets", {})

    def fill(node: dict) -> None:
        name = (node.get("data") or {}).get("name")
        if name in sets:
            node["data"] = {"values": sets[name]}
        for layer in node.get("layer", []):
            fill(layer)

    fill(spec)
    shared = spec.pop("data", None)  # Streamlit takes data at the top of a spec out again
    if shared:
        for layer in spec["layer"]:
            layer.setdefault("data", shared)
    return spec
