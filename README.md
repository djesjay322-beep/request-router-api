# Request Router API

A small FastAPI service that classifies a customer message (billing, technical, sales, complaint, other),
sets a priority and drafts a one-line reply. n8n can call it from an HTTP Request node, the same way
my Vyasa bot routes learner requests inside n8n.

```bash
pip install -r requirements.txt
uvicorn app:app --port 8000
curl -s localhost:8000/route -H 'content-type: application/json' -d '{"message":"Login error, site is down, urgent"}'
python -m pytest -q
```

- Default mode uses keyword rules, no API key needed.
- Set `ROUTER_LLM_PROVIDER` (for example `gemini`) plus its `*_API_KEY` to classify with an LLM.
  If the model fails or returns invalid JSON, it falls back to the rules.
- Tested: 8 pytest tests (test_app.py) (rules, validation, LLM path with a stub, fallback). The LLM path has not been run against a live provider.

## How this was built
I build with AI coding assistants. I directed the design, ran and read the tests, and can explain every part.
I do not claim hand-written coding speed.
