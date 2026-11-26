"""Interactive chat in the terminal."""
from agent import CustomerCareAgent

if __name__ == "__main__":
    agent = CustomerCareAgent()
    print(f"Customer Care Agent ({agent.mode} mode). Type 'quit' to exit.\n")
    while True:
        msg = input("You: ").strip()
        if msg.lower() in {"quit", "exit"}:
            break
        reply, trace = agent.run(msg)
        for t in trace:
            print(f"  [tool] {t['tool']}({t['args']})")
        print(f"Agent: {reply}\n")
