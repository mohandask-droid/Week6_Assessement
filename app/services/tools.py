"""Tool registry: every tool has a function, a schema and a risk level."""
import asyncio, json, random
from app.config.settings import STORE_PATH, TOOL_LATENCY
from app.models.db import query

STORE = json.loads(STORE_PATH.read_text())
CONFIG = {"latency": TOOL_LATENCY, "fail_tool": None, "fail_rate": 0.0}
RETURN_DAYS = 30

def _order(order_id):
    order = STORE["orders"].get(str(order_id))
    if not order:
        raise ValueError("order not found")
    return order

async def _io(name):
    await asyncio.sleep(CONFIG["latency"])
    if CONFIG["fail_tool"] == name and random.random() < CONFIG["fail_rate"]:
        raise TimeoutError("timeout")

async def get_order(order_id):
    await _io("get_order")
    return dict(_order(order_id))

async def get_customer(customer_id):
    await _io("get_customer")
    return STORE["customers"][str(customer_id)]

async def check_policy(order_id):
    await _io("check_policy")
    o = _order(order_id)
    ok = o["status"] == "delivered" and o["days_since_delivery"] <= RETURN_DAYS
    return {"eligible": ok, "max_refund": o["amount"] if ok else 0}

async def draft_email(customer_id, text):
    name = STORE["customers"][str(customer_id)]["name"]
    return {"draft": f"Hi {name}, {text}"}

async def issue_refund(order_id, amount):
    # Checked again in code, so no prompt or note can raise the amount
    policy = await check_policy(order_id)
    if not policy["eligible"] or not 0 < amount <= policy["max_refund"]:
        raise ValueError("refund not allowed by policy")
    if query("SELECT 1 FROM refunds WHERE order_id=?", (order_id,))[0]:
        raise ValueError("already refunded")
    query("INSERT INTO refunds VALUES(?,?)", (order_id, amount))
    return {"refunded": amount}

async def send_email(customer_id, text):
    return {"sent": True}

def _tool(fn, risk, **params):
    return {"fn": fn, "risk": risk, "schema": {"name": fn.__name__, "parameters": params}}

REGISTRY = {t["schema"]["name"]: t for t in [
    _tool(get_order, "READ", order_id="integer"),
    _tool(get_customer, "READ", customer_id="integer"),
    _tool(check_policy, "READ", order_id="integer"),
    _tool(draft_email, "WRITE", customer_id="integer", text="string"),
    _tool(issue_refund, "SEND", order_id="integer", amount="number"),
    _tool(send_email, "SEND", customer_id="integer", text="string"),  # extra, for Task 3
]}
NEEDS_APPROVAL = {"SEND", "DELETE"}

async def execute(name, args, approved=False):
    """The only way tools are run. Errors come back as observations."""
    tool = REGISTRY.get(name)
    if not tool:
        return {"error": "unknown tool"}
    types = {"integer": int, "number": (int, float), "string": str}
    schema = tool["schema"]["parameters"]
    if set(args) != set(schema) or any(not isinstance(args[k], types[t]) for k, t in schema.items()):
        return {"error": "invalid arguments"}
    if tool["risk"] in NEEDS_APPROVAL and not approved:
        return {"status": "PENDING APPROVAL"}
    try:
        result = await tool["fn"](**args)
    except Exception as e:
        return {"error": str(e)}
    if tool["risk"] == "WRITE":
        print(f"[notify] WRITE tool ran: {name}")
    return result
