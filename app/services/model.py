"""Rule-based stand-in for an LLM, so the project runs without an API key.
Replace decide() with a real LLM call; the loop and the safety checks stay the same."""
from app.config.settings import MAX_RETRIES

def decide(state):
    """Return (thought, [(tool, args), ...]) or (thought, final_answer_string)."""
    oid, cid, hist = state["order_id"], state["customer_id"], state["history"]
    done = {h["action"]: h["observation"] for h in hist}
    if hist and "error" in hist[-1]["observation"]:
        last = hist[-1]
        fails = sum(1 for h in hist if h["action"] == last["action"] and "error" in h["observation"])
        if fails <= MAX_RETRIES and "timeout" in last["observation"]["error"]:
            return f"Timeout, retry {fails}", [(last["action"], last["input"])]
        return "Cannot continue", "Sorry, the request could not be completed. No refund was issued."

    lookups = [("get_order", {"order_id": oid}), ("get_customer", {"customer_id": cid}),
               ("check_policy", {"order_id": oid})]
    if not state["parallel"]:
        lookups = [lookups[0], lookups[2]]
    missing = [c for c in lookups if c[0] not in done or "error" in done[c[0]]]
    if missing:
        return "Look up the facts", missing if state["parallel"] else missing[:1]

    order, policy = done["get_order"], done["check_policy"]
    if order["customer_id"] != cid:
        return "Ownership check failed", "This order does not belong to this customer. No refund issued."
    decision = done.get("issue_refund")
    if policy["eligible"] and decision is None:
        # amount comes from the policy result, never from free text such as order notes
        return "Eligible, request refund", [("issue_refund", {"order_id": oid, "amount": policy["max_refund"]})]
    refunded = bool(decision) and "refunded" in decision
    text = (f"your refund of Rs {decision['refunded']} for order {oid} has been issued."
            if refunded else f"a refund was not issued for order {oid}.")
    if "draft_email" not in done:
        return "Draft the customer email", [("draft_email", {"customer_id": cid, "text": text})]
    return "Done", done["draft_email"]["draft"]
