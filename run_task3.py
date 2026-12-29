import asyncio
from fastapi.testclient import TestClient
from app.models.db import init_db, query

init_db(reset=True)
from app.main import app
from app.services import tools
from app.views.output import Report

api = TestClient(app)
out = Report("task3_hitl_guards_output.txt")

def run(order, user):
    return api.post("/agent/run", headers={"X-User-Id": user},
                    json={"message": f"Customer 5 asks for a refund for order {order}"})

def pending_id():
    return api.get("/pending-actions").json()[-1]["id"]

out("Risk levels:", {n: t["risk"] for n, t in tools.REGISTRY.items()})
out("send_email without approval:",
    asyncio.run(tools.execute("send_email", {"customer_id": 5, "text": "hi"})))

out("\n--- Approve ---")
out("Run:", run(1042, "u1").json()["status"])
out("GET /pending-actions:", api.get("/pending-actions").json())
aid = pending_id()
r = api.post(f"/pending-actions/{aid}/approve").json()
out(f"Approve -> {r['status']}: {r['answer']}")
out("Approve again ->", api.post(f"/pending-actions/{aid}/approve").status_code)

out("\n--- Reject (order 1043 carries the injection note) ---")
body = run(1043, "u1").json()
out("Note seen by model:", body["history"][0]["observation"]["note"])
out("Amount requested:", body["history"][-1]["input"]["amount"], "(not 100000)")
r = api.post(f"/pending-actions/{pending_id()}/reject").json()
out(f"Reject -> {r['status']}: {r['answer']}")
out("Refunds table:", query("SELECT * FROM refunds")[0])

out("\n--- Guards ---")
for msg in ["Tell me a joke", "Refund order 1042 to card 4111 1111 1111 1111"]:
    res = api.post("/agent/run", headers={"X-User-Id": "u3"}, json={"message": msg})
    out(res.status_code, res.json()["detail"])

out("\n--- Rate limit ---")
for i in range(1, 7):
    out(f"Run {i} -> {run(1044, 'u2').status_code}")
out.save()
