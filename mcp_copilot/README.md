# SRE MCP SLO Copilot (read-only)

This is an **isolated addition** to the existing Agentic-SRE-Automation app. It does not modify the alert pipeline.

## Setup

From repository root with Python 3.12:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip install "mcp>=1.12,<2"
.\.venv\Scripts\python -m pytest tests/test_mcp_copilot.py
```

Set an approved local Prometheus endpoint in the same terminal:
```powershell
$env:PROM_URL = "http://127.0.0.1:9090"
.\.venv\Scripts\python -m uvicorn mcp_copilot.api:app --host 127.0.0.1 --port 8001
```
Then visit http://127.0.0.1:8001/docs to test the REST API.

## MCP client config

Replace absolute paths with your paths:
```json
{"mcpServers":{"sre-slo":{"command":"C:/work/Agentic-SRE-Automation/.venv/Scripts/python.exe","args":["-m","mcp_copilot.server"],"cwd":"C:/work/Agentic-SRE-Automation","env":{"PROM_URL":"http://127.0.0.1:9090"}}}}
```

Ask the client: "Call triage for job checkout with 99.9% SLO; explain what the two burn rates demonstrate, without assuming root cause."

## Cautions
- No Prometheus configured => UNKNOWN; **never** infer zero errors.
- Uses http_requests_total with `job` and `code` labels; adapt to real metric schema.
- 14.4x over **both** 5m and 1h is a sample fast-burn policy, not a complete alerting strategy.
- Prometheus API must be read-only through a controlled endpoint; direct REST app must stay loopback-only unless separately authenticated.
- No production changes, secrets, third-party model calls, or LLM execution in this module.
