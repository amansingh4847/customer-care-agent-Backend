"""Customer care agent: LLM tool-calling loop with an offline rule-based fallback."""
import json
import os
import re

from dotenv import load_dotenv
from tools import TOOL_SCHEMAS, call_tool

load_dotenv()

MODEL = os.getenv("MODEL", "")  # optional override for any provider

# Free OpenAI-compatible providers: (api key env var, base url, default model)
FREE_PROVIDERS = {
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"),
    "gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai/", "MODEL"),
    "openrouter": ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1", "meta-llama/llama-3.3-70b-instruct:free"),
}
OPENAI_TOOLS = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                 "parameters": t["input_schema"]}} for t in TOOL_SCHEMAS]
MAX_STEPS = 6

SYSTEM = """You are a polite customer care agent for an online store.
Decide which tool to use for each request:
- order tracking -> get_order_status
- refund/return -> check_refund_eligibility (ask for the order id if missing)
- general questions -> search_faq (if confidence is below 0.25, create_ticket)
- angry customer, legal threat, or request for a human -> escalate_to_human
Never invent order details; only use tool results. Keep replies short and friendly."""

NEGATIVE = {"angry", "terrible", "worst", "useless", "ridiculous", "unacceptable",
            "furious", "scam", "hate", "awful", "horrible", "fraud"}
ESCALATE_WORDS = {"human", "manager", "lawyer", "legal", "sue", "consumer court"}


class CustomerCareAgent:
    def __init__(self):
        self.history = []
        self.client = None
        self.model = None
        self.mode = "offline"
        provider = os.getenv("PROVIDER", "").lower()  # optional: force groq / gemini / openrouter / anthropic

        if os.getenv("ANTHROPIC_API_KEY") and provider in ("", "anthropic"):
            import anthropic
            self.client = anthropic.Anthropic()
            self.model = MODEL or "claude-sonnet-4-6"
            self.mode = "anthropic"
            return
        for name, (key_env, base_url, default_model) in FREE_PROVIDERS.items():
            if os.getenv(key_env) and provider in ("", name):
                from openai import OpenAI
                self.client = OpenAI(api_key=os.getenv(key_env), base_url=base_url)
                self.model = MODEL or default_model
                self.mode = name
                return

    def run(self, message: str):
        """Returns (reply, trace) where trace lists the tool calls made.
        If the API fails (rate limit, no internet), falls back to offline mode."""
        if self.mode == "offline":
            return self._run_offline(message)
        try:
            if self.mode == "anthropic":
                return self._run_llm(message)
            return self._run_openai(message)
        except Exception as e:
            print(f"  [warning] {self.mode} API failed ({type(e).__name__}); using offline fallback")
            return self._run_offline(message)

    # ---------- LLM agent loop ----------
    def _run_llm(self, message):
        self.history.append({"role": "user", "content": message})
        trace = []
        for _ in range(MAX_STEPS):
            resp = self.client.messages.create(
                model=self.model, max_tokens=1000, system=SYSTEM,
                tools=TOOL_SCHEMAS, messages=self.history)
            self.history.append({"role": "assistant", "content": resp.content})
            if resp.stop_reason != "tool_use":
                return "".join(b.text for b in resp.content if b.type == "text"), trace
            results = []
            for block in resp.content:
                if block.type == "tool_use":
                    out = call_tool(block.name, block.input)
                    trace.append({"tool": block.name, "args": block.input, "result": out})
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": json.dumps(out)})
            self.history.append({"role": "user", "content": results})
        return "Sorry, I couldn't complete that. A human agent will follow up.", trace

    # ---------- OpenAI-compatible loop (Groq / Gemini / OpenRouter) ----------
    def _run_openai(self, message):
        if not self.history:
            self.history.append({"role": "system", "content": SYSTEM})
        self.history.append({"role": "user", "content": message})
        trace = []
        for _ in range(MAX_STEPS):
            resp = self.client.chat.completions.create(
                model=self.model, messages=self.history, tools=OPENAI_TOOLS,
                tool_choice="auto", max_tokens=800)
            msg = resp.choices[0].message
            entry = {"role": "assistant", "content": msg.content or ""}
            if msg.tool_calls:
                entry["tool_calls"] = [{"id": tc.id, "type": "function",
                                        "function": {"name": tc.function.name,
                                                     "arguments": tc.function.arguments}}
                                       for tc in msg.tool_calls]
            self.history.append(entry)
            if not msg.tool_calls:
                return msg.content or "", trace
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                out = call_tool(tc.function.name, args)
                trace.append({"tool": tc.function.name, "args": args, "result": out})
                self.history.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(out)})
        return "Sorry, I couldn't complete that. A human agent will follow up.", trace

    # ---------- Offline fallback (no API key) ----------
    def _run_offline(self, message):
        low = message.lower()
        trace = []

        def use(name, **args):
            out = call_tool(name, args)
            trace.append({"tool": name, "args": args, "result": out})
            return out

        m = re.search(r"ord[- ]?(\d+)", low)
        order_id = f"ORD-{m.group(1)}" if m else None

        # 1. Sentiment / escalation check
        if any(w in low for w in NEGATIVE) or any(w in low for w in ESCALATE_WORDS):
            use("create_ticket", summary=message, priority="high")
            out = use("escalate_to_human", reason="Angry customer or explicit request for a human")
            return ("I'm really sorry about this experience. I've escalated your case to a human "
                    "agent who will contact you shortly."), trace

        # 2. Refund intent
        if any(w in low for w in ("refund", "return", "money back")) and not (("policy" in low or "how" in low) and not order_id):
            if not order_id:
                return "Happy to help with your refund. Could you share your order id (e.g. ORD-1002)?", trace
            r = use("check_refund_eligibility", order_id=order_id)
            if not r["found"]:
                return f"I couldn't find order {order_id}. Could you double-check the id?", trace
            if r["eligible"]:
                return f"Good news: {order_id} is eligible for a refund of ${r['refund_amount']}. {r['reason']}", trace
            return f"Sorry, {order_id} isn't eligible for a refund. {r['reason']}", trace

        # 3. Order tracking intent
        if any(w in low for w in ("track", "where is", "status", "order", "delivery")) and "cancel" not in low:
            if not order_id:
                return "Sure, I can check that. What's your order id (e.g. ORD-1001)?", trace
            o = use("get_order_status", order_id=order_id)
            if not o["found"]:
                return f"I couldn't find order {order_id}. Could you double-check the id?", trace
            eta = f" Expected delivery in {o['eta']}." if o["eta"] else ""
            return f"Your order {order_id} ({o['item']}) is currently {o['status']}.{eta}", trace

        # 4. FAQ retrieval, else ticket
        faq = use("search_faq", query=message)
        if faq["confidence"] >= 0.25:
            return faq["answer"], trace
        t = use("create_ticket", summary=message)
        return f"I'm not sure about that, so I've created ticket {t['ticket_id']} for our team to follow up.", trace