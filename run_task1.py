import asyncio
from app.config.settings import AUDIT_PATH
from app.models.db import init_db
from app.services import agent
from app.views.output import Report

async def main():
    init_db(reset=True)
    AUDIT_PATH.unlink(missing_ok=True)
    out = Report("task1_agent_audit_output.txt")
    out("Task: Customer 5 asks for a refund for order 1042")
    state = await agent.run(agent.new_state(1042, 5))
    out.audit(state["run_id"])
    out("Run status:", state["status"])
    out("\nFull audit trail (JSONL):")
    for line in AUDIT_PATH.read_text().splitlines():
        out(line)
    out.save()

asyncio.run(main())
