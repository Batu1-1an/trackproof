"""Schema checks for the behavioural eval fixtures in tests/evals/."""

from __future__ import annotations

import json
from pathlib import Path

EVALS = Path(__file__).resolve().parent / "evals"


def test_eval_files_have_a_valid_shape():
    files = sorted(EVALS.glob("*.json"))
    assert files, "no eval files found"
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["name"].startswith("trackproof-")
        evals = data["evals"]
        assert evals, f"{path.name} has no evals"
        ids = [item["id"] for item in evals]
        assert len(ids) == len(set(ids)), f"duplicate eval ids in {path.name}"
        for item in evals:
            assert isinstance(item["prompt"], str) and item["prompt"].strip()
            assert isinstance(item["expected_output"], str) and item["expected_output"].strip()
            assert isinstance(item["expectations"], list) and item["expectations"]
            assert all(isinstance(x, str) and x.strip() for x in item["expectations"])
