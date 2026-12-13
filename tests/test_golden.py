"""Runs every golden case. Add cases in golden_cases.py, not here."""
from pycobuddy_core import precheck
from pycobuddy_core.runner import run

from golden_cases import CASES, RUNTIME_CASES


def test_pre_run_cases():
    for case in CASES:
        got = [(d.certainty.value, d.stage.value, d.pack_key, d.span.line)
               for d in precheck(case["source"]).ordered]
        assert got == case["expect"], f"{case['name']}: got {got}"


def test_runtime_cases():
    for source, key, line in RUNTIME_CASES:
        result = run(source)
        assert result.status == "error", source
        assert (result.error.pack_key, result.error.span.line) == (key, line), (source, result.error)
