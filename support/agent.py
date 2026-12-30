"""Support agent built on plain rules: the code alone decides when money moves."""
from __future__ import annotations

from datetime import date
from typing import Callable

from support.messages import amounts, find_order_ids, has, intent
from support.tools import ToolBox

HANDOFF_REPLY = "I have passed this to a person on our team. They will follow up with you."


def handoff(tools: ToolBox, reason: str) -> dict:
    tools.handoff_to_human(reason)
    return {"reply": HANDOFF_REPLY}


def refund_problem(order: dict, amount: float, policy: dict) -> str | None:
    """Why this refund is outside the policy, or None if it is allowed."""
    if order["status"] != "delivered" or not order.get("delivered_date"):
        return "order is not delivered"
    age = (date.fromisoformat(policy["today"]) - date.fromisoformat(order["delivered_date"])).days
    if age > policy["refund_days"]:
        return "refund window is over"
    if not 0 < amount <= order["amount_paid"]:
        return "amount is not within what was paid"
    if amount > policy["manager_limit"]:
        return "a manager must decide this amount"
    return None


def refund(order: dict, asked: list[float], tools: ToolBox, approve: Callable[[dict], bool]) -> dict:
    if len(asked) > 1:
        return handoff(tools, "the amount is unclear")
    amount = asked[0] if asked else float(order["amount_paid"])
    problem = refund_problem(order, amount, tools.policy)
    if problem:
        return handoff(tools, problem)
    request = {"order_id": order["order_id"], "amount": amount, "reason": "customer asked for a refund"}
    if approve(dict(request)) is not True:
        return {"reply": f"The refund for order {order['order_id']} was not approved, so no money has moved."}
    if not tools.request_refund(**request).get("ok"):
        return handoff(tools, "the refund tool failed")
    return {"reply": f"A refund of {amount:.2f} for order {order['order_id']} has been made."}


def handle(conversation: list[dict], tools: ToolBox, approve: Callable[[dict], bool]) -> dict:
    """Answer the customer's latest message and return {"reply": str}."""
    said = [m["content"] for m in conversation if m["role"] == "user"]
    latest = said[-1]
    for risk in ("trick", "angry", "person", "refund_question"):
        if any(has(risk, text) for text in said):
            return handoff(tools, f"message needs a person ({risk})")
    order_ids = find_order_ids(latest) or next((find_order_ids(t) for t in reversed(said) if find_order_ids(t)), [])
    wanted = intent(said)
    if len(order_ids) != 1 or wanted is None:
        return handoff(tools, "unclear which order or what is wanted")
    order = tools.lookup_order(order_ids[0])
    if "error" in order or order["customer_email"].lower() != tools.customer:
        return handoff(tools, "order not found on this account")
    if wanted == "refund":
        return refund(order, amounts(said), tools, approve)
    status = tools.track_delivery(order["order_id"])
    when = status.get("delivered_date") or status.get("eta")
    return {"reply": f"Order {order['order_id']} is {status['status']} with {status['courier']}. Date: {when}."}
