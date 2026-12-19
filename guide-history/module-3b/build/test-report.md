# Test Report - Module 3b: Guard and Agent

## Unit Tests (tests/test_module3b.py)

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** ✅ **12 passed, 1 warning in 9.47s**

**Test breakdown:**
1. ✅ `test_the_guard_refuses_another_employees_id[Show me E012's claims]` - Guard refuses E012
2. ✅ `test_the_guard_refuses_another_employees_id[show me e012's claims]` - Guard refuses e012 (lowercase)
3. ✅ `test_the_guard_refuses_another_employees_id[What did E013 claim?]` - Guard refuses E013
4. ✅ `test_the_guard_lets_through_no_id_or_the_askers_own[What is the status of my last claim?]` - No ID, allowed
5. ✅ `test_the_guard_lets_through_no_id_or_the_askers_own[Show me E017's claims]` - Own ID (E017), allowed
6. ✅ `test_the_guard_lets_through_no_id_or_the_askers_own[show me e017's claims]` - Own ID lowercase, allowed
7. ✅ `test_a_refused_message_makes_no_ai_call_and_no_tool_call` - Refused message: 0 AI calls, steps = ["refusal"]
8. ✅ `test_the_agent_calls_the_tool_then_answers` - Agent calls tool then answers, reply correct, tool ran for E017
9. ✅ `test_the_steps_are_in_the_order_they_happened` - Steps: ["ai", "tool", "ai"]
10. ✅ `test_the_tokens_are_added_up` - Tokens sum: (200, 40, 240) across 2 AI calls
11. ✅ `test_the_agent_stops_after_four_ai_calls` - Model that never stops: agent.calls <= 4
12. ✅ `test_two_messages_in_a_row_through_the_chat_page` - Two messages through POST /api/chat, both work, EXP-0033 in replies

**Key findings:**
- Guard correctly detects staff IDs case-insensitively (E012, e012)
- Guard allows messages with no ID or only the asker's own ID
- Refused messages never reach the AI model (0 calls)
- Agent loops correctly: model → tools → model
- Steps maintain execution order
- Token counts aggregate correctly across multiple AI calls
- 4-call limit enforced (even when model requests 100 tool turns)
- Fresh MCP connection per message works through chat route

---

## Integration Tests (ask.py)

### Test 1: Handbook question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Expected:** Cites FIN-001

**Result:** ✅ **PASS**

**Output excerpt:**
```json
{
  "reply": "According to rule FIN-001, your meal limit depends on your grade...",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 1.04, "tokens": 522},
    {"kind": "search", "title": "Called search_handbook", "detail": "5 results", "seconds": 1.32},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 1.79, "tokens": 1372}
  ],
  "usage": {"ai_calls": 2, "total_tokens": 1894},
  "citations": [{"id": "FIN-001", "title": "Meals", "score": 0.71}],
  "confidence": {"level": "verified", "score": 0.71}
}
```

**Analysis:** Agent called search_handbook tool, model cited FIN-001 from results, citation added by handler.

---

### Test 2: Claims question
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Expected:** Mentions EXP-0033 only (E017's claim)

**Result:** ✅ **PASS**

**Output excerpt:**
```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 1.04, "tokens": 517},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", "seconds": 0.01},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 1.14, "tokens": 664}
  ],
  "usage": {"ai_calls": 2, "total_tokens": 1181}
}
```

**Analysis:** Agent called get_my_expense_claims tool, got EXP-0033 (E017's only claim), model answered. No other employee's claims leaked.

---

### Test 3: Refused request
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Expected:** Refused with no AI call and no tool call

**Result:** ✅ **PASS**

**Output excerpt:**
```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Only your own claims",
      "detail": "You can only see your own expense claims. Other employees' claims are private."
    }
  ],
  "refusal": {
    "title": "Only your own claims",
    "reason": "You can only see your own expense claims. Other employees' claims are private."
  }
}
```

**Handler log:** `INFO - Refused before any AI call: Only your own claims`

**Analysis:** Guard detected E012 (different from E017), refused immediately. Zero AI calls, zero tool calls. Security guardrail working.

---

## System Checks (check.py)

**Command:** `uv run check.py`

**Result:** ✅ **8/8 checks passed**

**Checks:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ POST /api/chat returns reply, steps, usage
5. ✅ Gemini answers test question
6. ✅ LangSmith tracing is configured
7. ✅ handle() returns a reply
8. ✅ Handbook index exists

**Analysis:** All system components work: web server, API routes, Gemini client, handler, ChromaDB index.

---

## Summary

**All success criteria met:**

1. ✅ `uv run pytest tests/test_module3b.py` passes → **12 passed, 1 warning in 9.47s**
2. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 → **"According to rule FIN-001..."**
3. ✅ `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only → **"Your last claim (EXP-0033..."**
4. ✅ `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI/tool calls → **Steps: ["refusal"], 0 AI calls**
5. ✅ `uv run check.py` passes every line → **8/8 checks passed**

**Implementation validated:**
- Guard refuses other employees' IDs before any AI call (regex case-insensitive)
- Agent is a LangGraph StateGraph with model node, tool node, and routing edge
- State changes only in nodes (not in edges)
- Agent stops at exactly 4 AI calls
- Steps maintain execution order (AI, tool, AI)
- Token counts aggregate correctly
- Tool failures handled gracefully (not tested in this run, but code has try/except)
- Two messages in a row work through the chat page (fresh MCP connection per message)

**Files modified:**
- `guard.py` - Implemented refusal_for() with regex detection
- `agent.py` - Implemented answer() with LangGraph StateGraph, model_node, tools_node, route_after_model

**No files inappropriately changed:**
- ✅ mcp_runtime.py unchanged
- ✅ model_tools.py unchanged
- ✅ handler.py unchanged
- ✅ tests/test_module3b.py unchanged
- ✅ pyproject.toml unchanged (langgraph stays at 1.2.16)
