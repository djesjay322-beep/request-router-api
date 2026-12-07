import sys
from pathlib import Path
from fastapi.testclient import TestClient
import app as appmod
c = TestClient(appmod.app)

def post(msg): return c.post("/route", json={"message": msg})

def test_billing():
    r = post("I was charged twice, please refund my payment").json()
    assert r["category"] == "billing" and r["source"] == "rules"

def test_technical_high_priority():
    r = post("Login error, our site is down, urgent").json()
    assert r["category"] == "technical" and r["priority"] == "high"

def test_sales():
    assert post("Can I get a demo and pricing?").json()["category"] == "sales"

def test_complaint_is_high():
    r = post("This is the worst service, I am very disappointed").json()
    assert r["category"] == "complaint" and r["priority"] == "high"

def test_unknown_goes_to_other():
    assert post("hello there").json()["category"] == "other"

def test_empty_message_rejected():
    assert post("").status_code == 422

def test_llm_failure_falls_back_to_rules(monkeypatch):
    monkeypatch.setenv("ROUTER_LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert post("refund my invoice").json()["source"] == "rules"

def test_llm_path_used_when_model_answers(monkeypatch):
    import llm
    monkeypatch.setenv("ROUTER_LLM_PROVIDER", "openai")
    monkeypatch.setattr(llm, "chat_json", lambda p, **k: {"category": "sales", "priority": "low", "reply_draft": "Hi"})
    r = post("anything").json()
    assert r["source"] == "llm" and r["category"] == "sales"
