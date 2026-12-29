import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "agent.db"
STORE_PATH = ROOT / "data" / "store.json"
AUDIT_PATH = ROOT / "outputs" / "audit.jsonl"
MAX_ITERATIONS = 8
MAX_RETRIES = 2
RATE_LIMIT, RATE_WINDOW = 5, 3600
TOOL_LATENCY = float(os.getenv("TOOL_LATENCY", "0.1"))
