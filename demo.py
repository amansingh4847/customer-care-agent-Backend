"""Runs sample conversations and saves a transcript to results/demo_output.md."""
import json
from pathlib import Path
from agent import CustomerCareAgent

TESTS = [
    "Where is my order ORD-1001?",
    "I want a refund for ORD-1002",
    "Can I return ORD-1003? I got it a while ago",
    "What is your return policy?",
    "How do I reset my password?",
    "How long does shipping take?",
    "This is the worst service ever, I want to talk to a manager!",
    "Track ORD-9999",
    "Do you sell gift cards for international customers?",
    "I need a refund",
]

if __name__ == "__main__":
    out = ["# Demo Results\n"]
    probe = CustomerCareAgent()
    out.append(f"Mode: **{probe.mode}**\n")
    for i, msg in enumerate(TESTS, 1):
        agent = CustomerCareAgent()  # fresh conversation per test
        reply, trace = agent.run(msg)
        out.append(f"## Test {i}\n**Customer:** {msg}\n")
        out.append("**Tool calls:** " + (", ".join(t["tool"] for t in trace) or "none") + "\n")
        out.append(f"**Agent:** {reply}\n")
        print(f"[{i}] {msg}\n    tools={[t['tool'] for t in trace]}\n    -> {reply}\n")
    Path("results").mkdir(exist_ok=True)
    Path("results/demo_output.md").write_text("\n".join(out))
    print("Saved results/demo_output.md")
