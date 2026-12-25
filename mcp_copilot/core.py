"""Read-only Prometheus error-budget investigation."""
import json
import math
import os
import re
from urllib.parse import urlencode
from urllib.request import urlopen


def query_counts(job: str, window: str):
    if not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}", job) or window not in ("5m", "1h"):
        raise ValueError("Invalid job or window")
    base = os.getenv("PROM_URL")
    if not base:
        raise RuntimeError("PROM_URL is not configured; live data is required")
    result = []
    for extra in ('', ',code=~"5.."'):
        promql = 'sum(increase(http_requests_total{job="%s"%s}[%s]))' % (job, extra, window)
        url = base.rstrip("/") + "/api/v1/query?" + urlencode({"query": promql})
        with urlopen(url, timeout=5) as response:
            payload = json.load(response)
        if payload.get("status") != "success":
            raise ValueError("Prometheus query failed")
        series = payload.get("data", {}).get("result", [])
        if len(series) != 1:
            raise ValueError("Missing or ambiguous Prometheus series")
        result.append(float(series[0]["value"][1]))
    return tuple(result)


def compute_burn(total: float, errors: float, target: float):
    if not all(math.isfinite(n) for n in (total, errors, target)):
        raise ValueError("Non-finite data")
    if total <= 0 or not 0 <= errors <= total or not 0 < target < 1:
        raise ValueError("Invalid counters or SLO target")
    fraction = errors / total
    return {"error_pct": round(100 * fraction, 5), "burn": round(fraction / (1 - target), 5)}


def triage(job: str = "checkout", target: float = 0.999) -> dict:
    """Check 5m AND 1h request-based 5xx error-budget burn, read-only."""
    result = {"job": job, "target": target, "source": "prometheus"}
    try:
        for window in ("5m", "1h"):
            result[window] = compute_burn(*query_counts(job, window), target)
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, ZeroDivisionError) as exc:
        return {**result, "status": "UNKNOWN", "reason": type(exc).__name__,
                "next_check": "Verify Prometheus connectivity, traffic, labels and target."}
    fast = all(result[window]["burn"] >= 14.4 for window in ("5m", "1h"))
    return {**result, "status": "FAST_BURN" if fast else "NO_FAST_BURN",
            "next_check": ("Check user impact, recent deployments and dependencies."
                           if fast else "Also inspect longer-window burn and latency.")}
