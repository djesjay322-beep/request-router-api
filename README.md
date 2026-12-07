# Request Router API

Live demo (free hosting, first request after idle takes about a minute): https://request-router-api.onrender.com  (API docs at /docs)

A small FastAPI service that classifies a customer message (billing, technical, sales, complaint, other),
sets a priority and drafts a one-line reply. n8n can call it from an HTTP Request node, the same way
my Vyasa bot routes learner requests inside n8n.

```bash
pip install -r requirements.txt
uvicorn app:app --port 8000
curl -s localhost:8000/route -H 'content-type: application/json' -d '{"message":"Login error, site is down, urgent"}'
python -m pytest -q
```

- With `GEMINI_API_KEY` set (Google free tier, model `gemini-3.5-flash-lite`, override with `LLM_MODEL`) it classifies with a live LLM call.
  With no key, or if the model fails or returns invalid JSON, it falls back to keyword rules. The response `source` field says which one answered (`llm` or `rules`).
- Other providers: set `ROUTER_LLM_PROVIDER` to `openai`, `groq`, `openrouter` or `anthropic` plus its `*_API_KEY`.
- Tested: 8 pytest tests (test_app.py, stubbed LLM, no network) plus real calls to Gemini on the free tier. Real outputs:
  - "I was charged twice, refund me urgently" -> billing, high, source llm
  - "How much is the pricing for 10 users? want a demo" -> sales, normal, source llm
- Deployed with the included Dockerfile on a free Render web service. The API key is a hosting secret, never in the repo.

## How this was built
I build with AI coding assistants. I directed the design, ran and read the tests, and can explain every part.
I do not claim hand-written coding speed.
