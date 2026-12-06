"""Attach matching calculation details to an existing screening report.

Source equality is a consistency check, not proof of a shared data snapshot.
"""

from copy import deepcopy
from typing import Any


def attach_details(report: dict[str, Any], details: list[dict[str, Any]]) -> dict[str, Any]:
    """Return an independent report after validating matching signal details."""
    indexed = {}
    for detail in details:
        name = detail["name"]
        if name in indexed:
            raise ValueError(f"Duplicate detail name: {name}")
        indexed[name] = detail

    names = [signal["name"] for signal in report["signals"]]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate signal name in report")
    unknown = indexed.keys() - set(names)
    if unknown:
        raise ValueError(f"Details absent from report: {sorted(unknown)}")

    result = deepcopy(report)
    for signal in result["signals"]:
        if signal["name"] not in indexed:
            continue
        detail = indexed[signal["name"]]
        for field in ("status", "sources", "missing"):
            if signal[field] != detail[field]:
                raise ValueError(f"{field} mismatch for signal {signal['name']}")
        signal["rule"] = deepcopy(detail["rule"])
        signal["values"] = deepcopy(detail["values"])
    return result
