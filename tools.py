"""Tools the agent can call. All data is mocked from the data/ folder."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).parent / "data"
ORDERS = json.loads((DATA / "orders.json").read_text())
FAQ = json.loads((DATA / "faq.json").read_text())

# NLP component: TF-IDF retrieval over the FAQ
_vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
_matrix = _vec.fit_transform([f["question"] + " " + f["answer"] for f in FAQ])

TICKETS = []
ESCALATIONS = []


def get_order_status(order_id: str) -> dict:
    order = ORDERS.get(order_id.upper())
    if not order:
        return {"found": False, "message": f"No order found with id {order_id}"}
    return {"found": True, "order_id": order_id.upper(), **order}


def check_refund_eligibility(order_id: str) -> dict:
    order = ORDERS.get(order_id.upper())
    if not order:
        return {"found": False, "message": f"No order found with id {order_id}"}
    days = order["days_since_delivery"]
    if days is None:
        return {"found": True, "eligible": False,
                "reason": "Order not delivered yet. It can be cancelled instead."}
    if days <= 30:
        return {"found": True, "eligible": True, "refund_amount": order["amount"],
                "reason": f"Delivered {days} days ago, within the 30-day window."}
    return {"found": True, "eligible": False,
            "reason": f"Delivered {days} days ago, outside the 30-day window."}


def search_faq(query: str) -> dict:
    scores = cosine_similarity(_vec.transform([query]), _matrix)[0]
    best = int(scores.argmax())
    return {"answer": FAQ[best]["answer"], "matched_question": FAQ[best]["question"],
            "confidence": round(float(scores[best]), 3)}


def create_ticket(summary: str, priority: str = "normal") -> dict:
    ticket = {"ticket_id": f"TKT-{len(TICKETS) + 5001}", "summary": summary, "priority": priority}
    TICKETS.append(ticket)
    return ticket


def escalate_to_human(reason: str) -> dict:
    ESCALATIONS.append(reason)
    return {"escalated": True, "reason": reason, "message": "A human agent will contact the customer shortly."}


TOOL_FUNCS = {
    "get_order_status": get_order_status,
    "check_refund_eligibility": check_refund_eligibility,
    "search_faq": search_faq,
    "create_ticket": create_ticket,
    "escalate_to_human": escalate_to_human,
}

TOOL_SCHEMAS = [
    {"name": "get_order_status", "description": "Look up the status of an order by its id (e.g. ORD-1001).",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "check_refund_eligibility", "description": "Check if an order is eligible for a refund.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "search_faq", "description": "Search the FAQ knowledge base for general questions (policies, shipping, payments, account).",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "create_ticket", "description": "Create a support ticket for issues you cannot resolve directly.",
     "input_schema": {"type": "object", "properties": {"summary": {"type": "string"},
                      "priority": {"type": "string", "enum": ["low", "normal", "high"]}}, "required": ["summary"]}},
    {"name": "escalate_to_human", "description": "Hand over to a human agent. Use for angry customers, legal threats, or when the customer asks for a human.",
     "input_schema": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]}},
]


def call_tool(name: str, args: dict) -> dict:
    return TOOL_FUNCS[name](**args)
