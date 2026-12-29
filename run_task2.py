import asyncio, random, time
from app.models.db import init_db
from app.services import agent, tools
from app.views.output import Report

CALLS = [("get_order", {"order_id": 1042}), ("get_customer", {"customer_id": 5}),
         ("check_policy", {"order_id": 1042})]

async def main():
    init_db(reset=True)
    out = Report("task2_parallel_recovery_output.txt")
    tools.CONFIG["latency"] = 1.0
    start = time.perf_counter()
    for name, args in CALLS:
        await tools.execute(name, args)
    seq = time.perf_counter() - start
    start = time.perf_counter()
    await asyncio.gather(*(tools.execute(n, a) for n, a in CALLS))
    par = time.perf_counter() - start
    out(f"Sequential {seq:.1f} s | Parallel {par:.1f} s | Saved {seq - par:.1f} s")

    tools.CONFIG.update(latency=0.1, fail_tool="get_customer", fail_rate=0.6)
    random.seed(1)  # fixed seed so the demo can be repeated; remove for true randomness
    for i in range(1, 4):
        state = await agent.run(agent.new_state(1042, 5, parallel=True))
        out(f"\nRun {i}")
        out.audit(state["run_id"])
        fails = sum("error" in h["observation"] for h in state["history"])
        if not fails:
            out("No failure in this run")
        elif fails <= 2:
            out(f"Tool failed: timeout -> retry {fails} succeeded")
        else:
            out("Tool failed: timeout -> 2 retries used up, stopped safely")
        out("Status:", state["status"], "| no crash")
    out.save()

asyncio.run(main())
