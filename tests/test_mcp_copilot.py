"""Offline unit tests: no Prometheus required."""
from unittest.mock import patch
from mcp_copilot.core import compute_burn, triage


def test_burn():
    assert compute_burn(10000, 180, .999)["burn"] == 18


def test_missing_source_is_unknown():
    with patch.dict("os.environ", {}, clear=True):
        assert triage()["status"] == "UNKNOWN"


def test_fast_burn():
    with patch("mcp_copilot.core.query_counts", side_effect=[(10000, 180), (120000, 1920)]):
        assert triage()["status"] == "FAST_BURN"


def test_short_spike_not_fast():
    with patch("mcp_copilot.core.query_counts", side_effect=[(100, 5), (10000, 1)]):
        assert triage()["status"] == "NO_FAST_BURN"


def test_no_requests_unknown():
    with patch("mcp_copilot.core.query_counts", return_value=(0, 0)):
        assert triage()["status"] == "UNKNOWN"
