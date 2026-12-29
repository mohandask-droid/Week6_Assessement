"""Agent loop. Stops on: final answer, terminal signal (pending approval) or 8 iterations."""
import asyncio, json, uuid
from app.config.settings import MAX_ITERATIONS
from app.models.db import query, save_run
from app.services import model, tools
from app.services.guards import sanitize, output_guard
from app.utils.audit import log

def new_state(order_id, customer_id, user_id="demo", parallel=False):
    return {"run_id": uuid.uuid4().hex[:8], "user_id": user_id, "order_id": order_id,
            "customer_id": customer_id, "parallel": parallel, "history": [],
            "iterations": 0, "status": "running", "answer": None}

def record(state, thought, action, args, obs):
    state["history"].append({"action": action, "input": args, "observation": obs})
    log(state["run_id"], len(state["history"]), thought, action, args, obs)

async def run(state):
    state["status"] = "running"
    while state["iterations"] < MAX_ITERATIONS:
        state["iterations"] += 1
        thought, step = model.decide(state)
        if isinstance(step, str):
            state.update(status="completed", answer=output_guard(step, state["history"]))
            log(state["run_id"], len(state["history"]) + 1, thought, "final_answer", {}, state["answer"])
            break
        results = await asyncio.gather(*(tools.execute(n, a) for n, a in step))
        for (name, args), obs in zip(step, results):
            record(state, thought, name, args, sanitize(obs))
            if obs.get("status") == "PENDING APPROVAL":
                query("INSERT INTO pending_actions(run_id,action,action_input) VALUES(?,?,?)",
                      (state["run_id"], name, json.dumps(args)))
                state["status"] = "waiting_approval"
        if state["status"] == "waiting_approval":
            break
    else:
        state.update(status="stopped_at_limit", answer="Step limit reached.")
    save_run(state)
    return state
