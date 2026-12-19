# Requirements - Module 3b: Guard and Agent

## Goal
Build an AI agent that safely answers employee questions about Finance rules and their own expense claims by calling the right tools, with two code-enforced security guardrails: refuse requests for other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
**What:** `guard.refusal_for(text, asker_id)` detects staff IDs (E followed by 3-4 digits, case-insensitive) in the message text. If any detected ID differs from the asker's own ID (compared case-insensitively), return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. If no IDs are found, or only the asker's own ID is found, return `None`.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns the refusal, with steps showing zero AI calls and zero tool calls.

### FR2: Agent loops between model and tools
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- **Model node**: calls `call_model()` with the conversation and available tools, increments `ai_calls`, appends the AI step, accumulates tokens, and stores Gemini's original response in the conversation
- **Tool node**: executes all requested tools via `call_tool()`, appends tool steps (including failures), collects results, and adds the tool reply to the conversation
- **Routing edge** after model: goes to tool node if tools were requested AND `ai_calls < 4`; otherwise goes to END
- **Edge** after tools: always returns to model node

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` calls the model, then `get_my_expense_claims`, then the model again, returning an answer mentioning EXP-0033.

### FR3: Agent stops at 4 AI calls
**What:** The agent makes at most 4 calls to `call_model()` for one message. After the 4th call, the routing edge goes to END even if the model requested tools. If the agent hits the limit without a final text answer, return `reply=""` (the handler substitutes a fallback).

**Test:** When a fake model requests tools 100 times, `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR4: Steps in execution order
**What:** Return `steps` as a list of dicts built by appending `ai_step()` and `tool_step()` results in the order operations happen. Each AI call adds one AI step; each tool call (including failures) adds one tool step.

**Test:** A message that calls the model, then one tool, then the model again produces `steps` with `kinds == ["ai", "tool", "ai"]`.

### FR5: Return complete result
**What:** `answer()` returns a dict with:
- `reply`: final text from the last model call, or `""` if stopped at limit
- `steps`: ordered list of AI and tool steps
- `ai_calls`: total number of model calls made
- `input_tokens`, `output_tokens`, `total_tokens`: summed from all AI calls' `usage_metadata`
- `tool_results`: list of `{"name": tool_name, "data": tool_result}` for each successful tool call (used by handler for citations)

**Test:** Token counts sum correctly across multiple AI calls; tool results list includes the claims data.

## Guardrails

### G1: No AI access to refused messages
**Code enforcement:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. A refusal returns immediately with zero AI calls and zero tool calls. The module prompt says "nothing about it ever reaches the model" and the test checks this.

**What must never happen:** An employee's question about another employee's claims reaches the AI model or triggers a tool call.

### G2: Hard limit on AI call count
**Code enforcement:** The model node increments `state["ai_calls"]` on every call. The routing edge reads this count and routes to END when `ai_calls >= 4`, refusing to execute any more tools even if the model requested them.

**What must never happen:** A confused or looping model makes 5 or more AI calls for one message, running up costs.

### G3: State changes only in nodes
**Code enforcement:** LangGraph nodes update state; edges only return routing decisions. This prevents the common bug where an edge sets `state["reply"]` but LangGraph ignores it, leaving the reply empty.

**What must never happen:** The agent returns an empty reply because state was changed in an edge instead of a node.

### G4: Tool failures don't crash the agent
**Code enforcement:** The tool node catches exceptions from `call_tool()`, wraps them with `tool_step()` showing the failure, and passes them to the model via `tool_reply()` so the model can respond or try another approach.

**What must never happen:** One failing tool (bad arguments, MCP error, etc.) terminates the entire agent before the model can answer.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module3b.py`): guard refuses other IDs, guard allows own ID or no ID, refused message makes no AI call, agent calls tools then answers, steps are ordered, tokens sum correctly, agent stops at 4 calls, two messages in a row work through the chat route.

2. **Integration tests** (`ask.py`): handbook question cites FIN-001, claims question mentions EXP-0033 only, refused request shows no AI/tool steps.

3. **System checks** (`check.py`): all files pass linting and structure checks.

## Out of Scope

- Conversation memory (each message is standalone)
- Follow-up questions back to the employee
- YAML allow-list for permitted questions
- Receipt or image handling
- Additional tools beyond the two already built

---

**Word count:** ~650 words (the student has to read all of it, so kept focused on the two functions and two guardrails)
