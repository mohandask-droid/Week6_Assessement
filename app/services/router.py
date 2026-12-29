"""Router + 3 specialist agents, and parallel sub-tasks."""
import asyncio
from app.services import agent, tools

KEYWORDS = {
    "refund": ("refund", "money back", "return my", "damaged", "reimburse"),
    "order-status": ("where is", "status", "track", "delivered", "arrive"),
}

def route(text):
    scores = {k: sum(w in text.lower() for w in words) for k, words in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "general-info"

async def refund_agent(order_id, customer_id):
    state = await agent.run(agent.new_state(order_id, customer_id))
    return f"Refund request: {state['status']}"

async def order_status_agent(order_id):
    o = await tools.execute("get_order", {"order_id": order_id})
    return f"Order {order_id} is {o.get('status', 'unknown')}."

async def general_info_agent():
    await asyncio.sleep(tools.CONFIG["latency"])
    return f"Returns are accepted within {tools.RETURN_DAYS} days of delivery."

async def orchestrate(order_id):
    parts = await asyncio.gather(order_status_agent(order_id), general_info_agent())
    return " ".join(parts)
