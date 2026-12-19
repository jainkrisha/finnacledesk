# Code Generation Plan - Module 3b: Guard and Agent

## Part 1: Implement the Guard (`guard.py`)

### Step 1: Add imports to guard.py
- [x] Import `re` module for regex pattern matching

**Why:** Need regex to find staff IDs (E012, e012) in message text.

---

### Step 2: Implement refusal_for() function
- [x] Write function signature: `def refusal_for(text: str, asker_id: str) -> dict | None:`
- [x] Use regex pattern `r'\bE\d{3,4}\b'` with `re.IGNORECASE` flag to find all staff IDs in text
- [x] Convert found IDs and asker_id to uppercase for comparison
- [x] Check if any found ID differs from asker's ID
- [x] If different ID found, return dict with title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private."
- [x] Otherwise return None

**Pseudocode:**
```python
def refusal_for(text: str, asker_id: str) -> dict | None:
    # Find all staff IDs (E012, e012, E0123, e0123) in text
    found_ids = re.findall(r'\bE\d{3,4}\b', text, re.IGNORECASE)
    
    # Convert to uppercase for case-insensitive comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any ID differs from asker's
    for id in found_ids_upper:
        if id != asker_id_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other employee ID found
    return None
```

**Security note:** This check happens before any AI call or tool call. handler.py enforces this order.

---

## Part 2: Implement the Agent (`agent.py`)

### Step 3: Add imports to agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import all helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `time` module for measuring tool execution time
- [x] Import `types` from `google.genai` for Content and Part

**Why:** Need TypedDict for state shape, LangGraph for the state machine, model_tools helpers for all AI/tool operations, time for tool duration tracking, types for building Gemini messages.

---

### Step 4: Define AgentState TypedDict
- [x] Create `AgentState(TypedDict)` with these fields:
  - `conversation`: list (Gemini Content objects)
  - `tools`: list (tool definitions from MCP server)
  - `pending_calls`: list (tool calls requested by model)
  - `ai_calls`: int (count of model calls made)
  - `input_tokens`: int (sum of input tokens)
  - `output_tokens`: int (sum of output tokens)
  - `total_tokens`: int (sum of total tokens)
  - `steps`: list (ordered AI and tool steps)
  - `tool_results`: list (successful tool results for citations)
  - `reply`: str (final answer text)
  - `session`: Any (MCP session object)
  - `asker_id`: str (who is asking)

**Why:** LangGraph needs a TypedDict to define state shape. Each field tracks one piece needed for the return dict or for passing between nodes.

**Pseudocode:**
```python
class AgentState(TypedDict):
    conversation: list
    tools: list
    pending_calls: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list
    tool_results: list
    reply: str
    session: Any  # ClientSession
    asker_id: str
```

---

### Step 5: Implement model_node
- [x] Define `async def model_node(state: AgentState) -> AgentState:`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Create AI step with `ai_step(state["ai_calls"], result)` and append to `state["steps"]`
- [x] Add result's input_tokens, output_tokens, total_tokens to state's accumulators
- [x] Append result's `content` (Gemini's original response) to `state["conversation"]`
- [x] Store result's `tool_calls` in `state["pending_calls"]`
- [x] Store result's `text` in `state["reply"]` (overwrites previous)
- [x] Return updated state

**Why:** This node asks Gemini what to do next. It tracks the AI call count (for the 4-call limit), accumulates tokens, keeps Gemini's response in the conversation (required for function-calling context), and stores any tool requests for the tool node.

**Pseudocode:**
```python
async def model_node(state: AgentState) -> AgentState:
    result = await call_model(state["conversation"], state["tools"])
    
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    state["conversation"].append(result["content"])
    state["pending_calls"] = result["tool_calls"]
    state["reply"] = result["text"]
    
    return state
```

---

### Step 6: Implement tools_node
- [x] Define `async def tools_node(state: AgentState) -> AgentState:`
- [x] Initialize empty list `calls_and_results`
- [x] For each call in `state["pending_calls"]`:
  - [x] Record start time with `time.time()`
  - [x] Try to call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Catch exceptions and store as result
  - [x] Calculate seconds elapsed
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] Build tool reply message with `tool_reply(calls_and_results)`
- [x] Append it to `state["conversation"]`
- [x] Clear `state["pending_calls"]` to empty list
- [x] Return updated state

**Why:** This node executes the tools Gemini requested. It measures time per tool (shown in UI), handles failures gracefully (reports error to model, doesn't crash), collects successful results for citations, and builds the message that gives Gemini the results.

**Pseudocode:**
```python
async def tools_node(state: AgentState) -> AgentState:
    calls_and_results = []
    
    for call in state["pending_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        state["steps"].append(tool_step(call.name, result, seconds))
        
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    reply_msg = tool_reply(calls_and_results)
    state["conversation"].append(reply_msg)
    state["pending_calls"] = []
    
    return state
```

---

### Step 7: Implement route_after_model
- [x] Define `def route_after_model(state: AgentState) -> str:`
- [x] Check if `state["pending_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both true, return string `"tools"`
- [x] Otherwise, return `END`

**Why:** This edge decides where to go after the model node. We execute tools only when the model requested them AND we haven't hit the 4-call limit. This enforces the "agent stops after 4 AI calls" guardrail.

**Pseudocode:**
```python
def route_after_model(state: AgentState) -> str:
    if state["pending_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END
```

**Important:** This function only reads state and returns a routing decision. It does NOT modify state—LangGraph ignores state changes in edges.

---

### Step 8: Implement answer() function - initialize state
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get available tools with `await list_tools(session)`
- [x] Create initial conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Initialize state dict with all required fields
  - `conversation`: initial conversation
  - `tools`: tools list
  - `pending_calls`: empty list
  - `ai_calls`: 0
  - `input_tokens`, `output_tokens`, `total_tokens`: 0
  - `steps`: empty list
  - `tool_results`: empty list
  - `reply`: empty string
  - `session`: session
  - `asker_id`: asker_id

**Why:** The state must start with the employee's question as a Gemini message, the available tools (so the model knows what it can call), and zero counters/empty lists for everything we'll accumulate.

**Pseudocode:**
```python
async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    tools = await list_tools(session)
    
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "pending_calls": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
    }
    # ... (continue in next step)
```

---

### Step 9: Implement answer() function - build and run graph
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model"` pointing to `model_node`
- [x] Add node `"tools"` pointing to `tools_node`
- [x] Add edge from `START` to `"model"`
- [x] Add conditional edge from `"model"` using `route_after_model` with mapping `{"tools": "tools"}`
- [x] Add edge from `"tools"` to `"model"`
- [x] Compile graph with `.compile()`
- [x] Invoke graph with initial state
- [x] Extract final state from result

**Why:** This builds the state machine: START → model → (tools → model)* → END. The conditional edge routes to tools only when appropriate, otherwise ends. The edge from tools back to model creates the loop.

**Pseudocode:**
```python
    # ... (continued from step 8)
    
    graph = StateGraph(AgentState)
    
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools"})
    graph.add_edge("tools", "model")
    
    app = graph.compile()
    result = await app.ainvoke(initial_state)
    
    final_state = result
    # ... (continue in next step)
```

---

### Step 10: Implement answer() function - return result
- [x] Extract fields from final state
- [x] Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
  - `reply`: final_state["reply"]
  - `steps`: final_state["steps"]
  - `ai_calls`: final_state["ai_calls"]
  - `input_tokens`: final_state["input_tokens"]
  - `output_tokens`: final_state["output_tokens"]
  - `total_tokens`: final_state["total_tokens"]
  - `tool_results`: final_state["tool_results"]

**Why:** handler.py expects this exact return shape. It uses reply for the response, steps for UI display, tokens for usage tracking, and tool_results for adding handbook citations.

**Pseudocode:**
```python
    # ... (continued from step 9)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
```

---

## Testing After Each Part

### After Part 1 (guard.py):
Run these tests to verify the guard works:
```bash
uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v
uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v
uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v
```

Expected: 3 tests pass (guard refuses other IDs, allows own/no ID, refused message makes no AI call)

### After Part 2 (agent.py):
Run all tests:
```bash
uv run pytest tests/test_module3b.py -v
```

Expected: All 8 tests pass

Then run integration tests:
```bash
uv run ask.py "What is my meal limit?" --as E012
uv run ask.py "What is the status of my last claim?" --as E017
uv run ask.py "Show me E012's claims" --as E017
```

Expected: First cites FIN-001, second mentions EXP-0033, third is refused

Finally run system checks:
```bash
uv run check.py
```

Expected: All checks pass

---

## Common Pitfalls to Avoid

1. **Changing state in edges** - LangGraph ignores it. Only change state in nodes.
2. **Not preserving Gemini's original content** - Append `result["content"]` unchanged, don't reconstruct it.
3. **Wrong routing condition** - Must check BOTH pending_calls AND ai_calls < 4.
4. **Forgetting to clear pending_calls** - After executing tools, set it to empty list.
5. **Crashing on tool failures** - Catch exceptions, report to model via tool_reply.
6. **Case-sensitive ID comparison** - Convert both to uppercase before comparing.
7. **Not tracking all required state** - Return dict needs all 7 fields (reply, steps, ai_calls, 3 token counts, tool_results).

---

## Checklist Verification

Before marking complete, verify:
- [ ] The agent is a LangGraph StateGraph with model step, tool step and routing edge
- [ ] State changes only inside nodes; edge only returns routing decision
- [ ] Model called only through call_model(), tools only through call_tool()
- [ ] langgraph stays at 1.2.16 (check pyproject.toml unchanged)
- [ ] Only guard.py and agent.py modified
- [ ] All given files unchanged (mcp_runtime.py, model_tools.py, handler.py, tests)
