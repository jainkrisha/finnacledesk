# Execution Plan - Module 3b: Guard and Agent

## Files to Change

### 1. `guard.py`
**Current state:** Contains empty `refusal_for()` function that raises NotImplementedError

**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text: str, asker_id: str) -> dict | None`:
  - Use case-insensitive regex `r'\bE\d{3,4}\b'` to find all staff IDs in text
  - Compare each found ID with `asker_id` case-insensitively
  - If any ID differs from asker's, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - Otherwise return `None`

**Why this order:** The guard is simpler (one function, no LangGraph) and must work first—the agent assumes refused messages never reach it.

---

### 2. `agent.py`
**Current state:** Contains empty `answer()` function that raises NotImplementedError, imports only `model_tools`

**Changes:**
- Add imports:
  - `from typing import TypedDict`
  - `from langgraph.graph import StateGraph, START, END`
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - `import time`

- Define `AgentState(TypedDict)` with fields:
  - `conversation`: list of Gemini Content objects
  - `tools`: list of tool definitions
  - `pending_calls`: list of tool calls from model
  - `ai_calls`: int counter
  - `input_tokens`, `output_tokens`, `total_tokens`: int accumulators
  - `steps`: list of step dicts
  - `tool_results`: list of `{"name": ..., "data": ...}` dicts
  - `reply`: str (final answer text)

- Implement `model_node(state: AgentState) -> AgentState`:
  - Call `await call_model(state["conversation"], state["tools"])`
  - Increment `state["ai_calls"]`
  - Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - Add tokens to accumulators
  - Append result's `content` (Gemini's original response) to conversation
  - Store `result["tool_calls"]` in `state["pending_calls"]`
  - Store `result["text"]` in `state["reply"]`
  - Return updated state

- Implement `tools_node(state: AgentState) -> AgentState`:
  - For each call in `state["pending_calls"]`:
    - Measure time with `time.time()`
    - Try `await call_tool(session, call.name, call.args, asker_id)`
    - Catch exceptions and store as result
    - Append `tool_step(call.name, result, seconds)` to `state["steps"]`
    - If successful, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Build tool reply message with `tool_reply(calls_and_results)`
  - Append it to conversation
  - Clear `state["pending_calls"]`
  - Return updated state

- Implement `route_after_model(state: AgentState) -> str`:
  - If `state["pending_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`:
    - Return `"tools"`
  - Else:
    - Return `END`

- Implement `answer(session: ClientSession, text: str, asker_id: str) -> dict`:
  - Get tools with `await list_tools(session)`
  - Initialize state with fresh conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - Build StateGraph:
    - Add node `"model"` with `model_node`
    - Add node `"tools"` with `tools_node`
    - Add edge from `START` to `"model"`
    - Add conditional edge from `"model"` using `route_after_model` that routes to `"tools"` or `END`
    - Add edge from `"tools"` to `"model"`
  - Compile graph
  - Invoke with initial state
  - Return final state's `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

**Why this order:** The agent needs all three pieces (nodes, routing, main function) to work. Build nodes first (they're independent), then routing (reads state), then the orchestration function that ties them together.

---

## Tests to Run

### Unit tests (locked)
`uv run pytest tests/test_module3b.py`

**What they check:**
- Guard refuses messages with other employee IDs (E012, e012, E013)
- Guard allows messages with no ID or asker's own ID (E017, e017)
- Refused message makes zero AI calls and zero tool calls
- Agent calls tool then answers, returning correct reply
- Steps are ordered ["ai", "tool", "ai"]
- Tokens sum correctly across multiple AI calls
- Agent stops at 4 AI calls even when model requests 100 tool turns
- Two messages in a row work through the chat page route

### Integration via ask.py
1. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 (search_handbook tool)
2. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only (get_my_expense_claims tool)
3. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI call and no tool call

### System checks
`uv run check.py` - must pass all checks

---

## What We Will NOT Do

Following the module's scope and the checklist's "Should" item:

- ❌ **Conversation memory** - each message is standalone; prior turns aren't kept
- ❌ **Follow-up questions** - the agent doesn't ask the employee for clarification
- ❌ **YAML allow-list** - no pre-filtering of permitted question types
- ❌ **Receipt or image handling** - text messages only
- ❌ **Additional tools** - only use the two already built (search_handbook, get_my_expense_claims)
- ❌ **Modify given files** - keep mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py unchanged
- ❌ **Change pinned versions** - langgraph stays at 1.2.16

The full FinnacleDesk build (shown by the facilitator) includes conversation memory, follow-up questions, and an allow-list. This module focuses on the core agent loop and two security guardrails.

---

## Architecture Diagram

```
Employee message
       ↓
   handler.py
       ↓
  guard.refusal_for() ──→ Refused? ──Yes──→ Return refusal (0 AI calls, 0 tool calls)
       ↓                                 
      No                                 
       ↓                                 
  agent.answer()                        
       ↓                                 
   StateGraph:                          
                                        
   START → model_node ──→ Tools requested AND < 4 calls? ──Yes──→ tools_node ──→ (back to model_node)
              ↓                                                        
             No                                                        
              ↓                                                        
            END                                                       
              ↓                                                        
   Return: reply, steps, tokens, tool_results
       ↓
   handler adds citations from tool_results
       ↓
   Return to chat page
```

**Key insight:** The guard is a gate before the agent. The agent is a loop: think (model) → act (tools) → think again. The routing edge reads the state to decide whether to loop or stop. State changes happen only in the nodes, never in the edges—this is LangGraph's design and the most common bug when learning it.

---

## Summary

**Two files, two functions:**
1. `guard.py` - `refusal_for()` with regex detection
2. `agent.py` - `answer()` with LangGraph StateGraph (2 nodes, 2 edges, state TypedDict)

**Testing:** 8 unit tests, 3 integration tests via ask.py, system checks

**Guardrails enforced in code:**
- Guard refuses before any AI call (regex check in guard.py)
- Agent stops at 4 calls (counter in model node, limit check in routing edge)
- State changes only in nodes (LangGraph architecture pattern)
- Tool failures don't crash agent (try/except in tools node)
