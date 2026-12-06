"""Regression for candidate discovery with the archived Coca-Cola filing."""
import runpy
from pathlib import Path

def test_coca_cola_candidate_discovery_and_approval_boundaries():
    root=Path(__file__).resolve().parents[1]
    script=root/"docs/S3-simplified-mvp/experiments/s3-concept-discovery/offline-test.py"
    runpy.run_path(str(script),run_name="__main__")
