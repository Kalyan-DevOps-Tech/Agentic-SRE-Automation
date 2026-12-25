"""Optional local-only REST API: uvicorn mcp_copilot.api:app."""
from fastapi import FastAPI
from .core import triage

app = FastAPI(title="SRE MCP SLO Copilot")
app.get("/triage")(triage)
