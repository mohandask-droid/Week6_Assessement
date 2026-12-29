import json, re
from fastapi import HTTPException
from app.models.db import query, load_run
from app.services import agent, tools
from app.services.guards import input_guard

async def start_run(message, user_id):
    ok, text = input_guard(message)
    if not ok:
        raise HTTPException(400, text)
    c, o = re.search(r"customer\s+(\d+)", text, re.I), re.search(r"order\s+(\d+)", text, re.I)
    if not (c and o):
        raise HTTPException(400, "Give a customer number and an order number.")
    return await agent.run(agent.new_state(int(o[1]), int(c[1]), user_id))

def list_pending():
    return query("SELECT * FROM pending_actions WHERE status='pending'")[0]

async def decide_action(action_id, approve):
    status = "approved" if approve else "rejected"
    # single UPDATE, so the same action cannot be approved twice
    changed = query("UPDATE pending_actions SET status=? WHERE id=? AND status='pending'",
                    (status, action_id))[2]
    if not changed:
        raise HTTPException(409, "Action not found or already decided")
    row = query("SELECT * FROM pending_actions WHERE id=?", (action_id,))[0][0]
    state, args = load_run(row["run_id"]), json.loads(row["action_input"])
    obs = await tools.execute(row["action"], args, approved=True) if approve else {"status": "REJECTED by human"}
    agent.record(state, f"Human {status}", row["action"], args, obs)
    return await agent.run(state)
