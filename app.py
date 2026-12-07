"""Request router API: POST a customer message, get back a category, priority and reply draft.
The same job an n8n 'classify and route' branch does, as a small HTTP service n8n can call
from an HTTP Request node. Uses an LLM when one is configured, otherwise keyword rules.
"""
import json, os, re
from typing import Literal, Optional
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Request Router")

Category = Literal["billing", "technical", "sales", "complaint", "other"]
RULES = {
    "billing": ["invoice", "refund", "payment", "charged", "bill"],
    "technical": ["error", "not working", "bug", "crash", "login", "cannot", "can't"],
    "sales": ["price", "quote", "demo", "buy", "plan", "pricing"],
    "complaint": ["angry", "worst", "complaint", "unacceptable", "disappointed"],
}

class In(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

class Out(BaseModel):
    category: Category
    priority: Literal["low", "normal", "high"]
    reply_draft: str
    source: Literal["rules", "llm"]

def by_rules(text: str) -> Out:
    t = text.lower()
    scores = {c: sum(w in t for w in ws) for c, ws in RULES.items()}
    cat = max(scores, key=scores.get) if max(scores.values()) else "other"
    high = cat == "complaint" or any(w in t for w in ["urgent", "asap", "immediately", "down"])
    replies = {
        "billing": "Thanks for reaching out. We will check your billing details and reply shortly.",
        "technical": "Sorry about the trouble. Please share a screenshot or the exact error and we will look into it.",
        "sales": "Thanks for your interest. We will send pricing details and can set up a demo.",
        "complaint": "We are sorry about your experience. A team member will contact you today.",
        "other": "Thanks for your message. A team member will get back to you soon.",
    }
    return Out(category=cat, priority="high" if high else "normal", reply_draft=replies[cat], source="rules")

def by_llm(text: str) -> Optional[Out]:
    provider = os.environ.get("ROUTER_LLM_PROVIDER") or ("gemini" if os.environ.get("GEMINI_API_KEY") else None)
    if not provider:
        return None
    from llm import chat_json  # optional dependency, see README
    prompt = ('Classify the message. Return JSON with keys category (billing|technical|sales|complaint|other), '
              'priority (low|normal|high) and reply_draft (one short polite sentence).\nMessage: ' + text)
    try:
        data = chat_json(prompt, provider=provider)
        return Out(**data, source="llm")
    except Exception:
        return None  # fall back to rules if the model fails or returns invalid JSON

@app.post("/route", response_model=Out)
def route(body: In):
    return by_llm(body.message) or by_rules(body.message)

PAGE = """<!doctype html><title>Request Router</title><body style="font-family:sans-serif;max-width:640px;margin:2em auto">
<h2>Request Router (live Gemini free tier)</h2><p>Type a customer message. Returns category, priority, reply draft.</p>
<textarea id=m rows=4 style="width:100%">I was charged twice for my invoice, please refund urgently</textarea><br>
<button onclick="go()">Route</button><pre id=o></pre>
<script>async function go(){const r=await fetch('/route',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({message:m.value})});o.textContent=JSON.stringify(await r.json(),null,2)}</script>
<p><a href="/docs">API docs</a></p></body>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/health")
def health():
    return {"ok": True}
