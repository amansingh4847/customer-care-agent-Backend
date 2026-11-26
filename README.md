# Customer Care Automation Agent

An agentic customer support assistant built for NLP coursework. A customer sends a message, and the agent reasons about what they need, picks the right tool (order lookup, refund check, FAQ search, ticket creation), and replies. If the customer is angry or asks for a human, it escalates the case.

> 🚧 **Status: under active development.** The current version is a working single-agent prototype. See [Roadmap](#-roadmap-under-development) for what is coming next.

---

## How It Works

```
Customer message
       |
       v
+---------------------+       +----------------------------------+
|    Agent (LLM with  | ----> |  Tools                           |
|    tool calling)    | <---- |  get_order_status                |
|                     |       |  check_refund_eligibility        |
|  intent + sentiment |       |  search_faq (TF-IDF retrieval)   |
|  decides next step  |       |  create_ticket                   |
+---------------------+       |  escalate_to_human               |
       |                      +----------------------------------+
       v
 Final reply to customer
```

**The agent loop:** reason → pick a tool → run it → read the result → reply (up to 6 steps per message).

### Project structure

```
customer-care-agent/
├── agent.py           # agent loop (LLM mode + offline fallback)
├── tools.py           # the 5 tools + mock data access
├── demo.py            # runs 10 sample conversations -> results/
├── chat.py            # interactive terminal chat
├── data/
│   ├── orders.json    # mock orders
│   └── faq.json       # FAQ knowledge base
├── results/           # saved demo output
├── requirements.txt
└── .env.example       # template for API keys
```

### NLP components
- **Intent handling:** the LLM chooses a tool through function calling (keyword rules in offline mode)
- **Sentiment / escalation:** LLM judgement (lexicon-based in offline mode)
- **FAQ retrieval:** TF-IDF (unigrams + bigrams) with cosine similarity and a confidence threshold
- **Fallback logic:** low-confidence questions become support tickets

### LLM providers
Set **one** key in a `.env` file (see `.env.example`):

| Provider | Env var | Cost |
|---|---|---|
| Google Gemini | `GEMINI_API_KEY` | Free tier |
| Groq | `GROQ_API_KEY` | Free tier |
| OpenRouter | `OPENROUTER_API_KEY` | Free tier |
| Anthropic Claude | `ANTHROPIC_API_KEY` | Paid |

Optionally set `PROVIDER=` to force a provider and `MODEL=` to override the default model name.

If no key is set, or the API fails (rate limit, no internet), the agent automatically falls back to a rule-based **offline mode**, so it always runs.

---

## Quick Start

```bash
pip install -r requirements.txt
python demo.py     # runs sample conversations and saves results/demo_output.md
python chat.py     # interactive chat
```

Try: `Where is my order ORD-1001?`, `I want a refund for ORD-1003`, `What is your return policy?`

---

## 🚧 Roadmap (Under Development)

This project is **actively being developed**. The current single-agent design is the foundation, and the next stages are planned as follows:

### 1. Multi-agent architecture
Instead of one agent doing everything, the system will be split into specialised agents, each handling a different task:
- **Router / Supervisor agent:** understands the request and delegates it to the right specialist
- **Order agent:** order tracking, delivery, and cancellations
- **Refund agent:** eligibility checks and refund processing
- **FAQ / Knowledge agent:** policy and general questions using retrieval
- **Escalation agent:** sentiment handling and human handoff

### 2. Planning
Agents will plan multi-step tasks (for example, check the order, verify refund eligibility, then raise a ticket) instead of reacting one step at a time.

### 3. Migration to LangGraph
The agent loop will be rebuilt as a **LangGraph** state graph, with agents as nodes and routing logic as edges. This allows clearer control flow, easier debugging, and reliable multi-agent coordination.

### 4. Agent memory
- **Short-term memory:** keep context across a conversation (such as an order ID the customer already gave)
- **Long-term memory:** remember customer history and past issues across sessions

### Other planned improvements
- Real database instead of mock JSON data
- Evaluation on a labelled intent dataset
- Web UI for the chat
- Multilingual support

---

## Limitations (current version)
- Uses mock data, not a real order system
- Single agent with no persistent memory between sessions
- Offline mode relies on simple keyword rules