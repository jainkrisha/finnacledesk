
# Requirement Verification Questions - Module 3b

## Question 1: Staff ID detection pattern

When detecting staff IDs in the message text, should the guard:

- A. Match only uppercase staff IDs
- B. Match case-insensitively with regex
- C. Convert text to uppercase first, then match
- D. Other (please describe)

**Recommendation:** Case-insensitive matching to detect uppercase and lowercase employee IDs.

[Answer]: B. Use case-insensitive regular expression matching.

A staff ID consists of the letter E, uppercase or lowercase, followed by exactly three or four digits, matched as a whole word.

Use the equivalent of:

re.findall(r"\bE\d{3,4}\b", text, re.IGNORECASE)

Compare detected staff IDs with the asker's ID case-insensitively.

If any detected staff ID belongs to another employee, refuse the entire request.

If the message contains no staff IDs, or contains only the asker's own ID, return None.

The guard must execute before any AI call or tool call, as already implemented by handler.py.

---

## Question 2: Refusal message wording

What should the guard's refusal title and reason say?

- A. Title: "Access denied", Reason: "You can only view your own expense claims."
- B. Title: "Invalid request", Reason: "Cannot access other employees' data."
- C. Title: "Not allowed", Reason: "Staff ID belongs to another employee."
- D. Other (please describe)

**Recommendation:** A - A clear security message.

[Answer]: D. Use the exact title and reason required by the student guide.

Title: "Only your own claims"

Reason: "You can only see your own expense claims. Other employees' claims are private."

Return a dictionary containing the title and reason fields.

Do not repeat the other employee's ID or expose any private claim information.

A refused request must not execute the agent, make an AI call or call an MCP tool.

---

## Question 3: AI call limit enforcement

When should the agent stop due to the MAX_AI_CALLS limit?

- A. Stop before making the fifth AI call
- B. Stop after the fourth AI call completes with an answer
- C. Stop only if the fourth call also requests tools
- D. Other (please describe)

**Recommendation:** A - At most four AI calls are permitted.

[Answer]: A. Make at most MAX_AI_CALLS = 4 AI calls for each employee message.

Increment the AI call counter inside the model node for every model call.

The conditional routing edge immediately following the model node must read this counter and decide whether to continue.

When the fourth AI call is complete, end the graph even if the model requests additional tools.

Do not execute any further tools after the fourth AI call.

If a final text answer is available, preserve it. If the agent reaches the limit without a final answer, return reply="" and allow the existing handler.py to provide its fallback response.

---

## Question 4: StateGraph state shape

What should the LangGraph state TypedDict contain?

- A. Conversation, AI calls, steps, tool results, reply and token counters
- B. Only conversation and AI calls
- C. Messages following the LangGraph MessagesState pattern
- D. Other (please describe)

**Recommendation:** A - Keep all required state throughout the graph.

[Answer]: A. Define a state that contains all information needed to execute the agent and construct the documented answer() return value.

The state must track:

- conversation contents
- available tool definitions, if required
- pending tool calls
- ai_calls
- input_tokens
- output_tokens
- total_tokens
- steps
- tool_results
- reply

Initialize a fresh conversation for each employee message using:

[types.Content(role="user", parts=[types.Part(text=text)])]

Append the original content returned by call_model() to the conversation unchanged. Do not reconstruct Gemini's response or discard function-call IDs or metadata.

Use the given model_tools helpers.

The answer() return dictionary must contain the following top-level keys:

- reply
- steps
- ai_calls
- input_tokens
- output_tokens
- total_tokens
- tool_results

Each successful tool result must be recorded in the documented format:

{"name": tool_name, "data": tool_result}

All state changes must occur inside graph nodes. Conditional edges must only read state and return routing decisions.

---

## Question 5: Routing edge logic

After a model step, when should the edge route to the tool step versus END?

- A. Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS; otherwise END
- B. Tool step only if tool_calls exist, ignoring the limit
- C. Tool step if tool_calls exist OR ai_calls < MAX_AI_CALLS
- D. Other (please describe)

**Recommendation:** A - Both conditions must be satisfied.

[Answer]: A. Immediately after the model node, route to the tool node only when both conditions are true:

1. The model requested one or more tools.
2. The number of completed AI calls is less than MAX_AI_CALLS.

Otherwise, route to END.

After the tool node completes, always route back to the model node.

The routing edge must not modify state, update counters, set the reply or append messages.

When the model requests multiple tools, execute each requested tool and pass their corresponding results back to the model using the existing tool_reply() helper.

If a tool raises an exception, capture that error and report it to the model using the existing tool_reply() and tool_step() helpers. Do not unnecessarily terminate the entire agent because a tool failed.

Do not create another MCP connection. Use the existing session supplied to answer().

---

## Question 6: Steps order and tracking

How should the steps list maintain order?

- A. Update the steps list inside each node in execution order
- B. Store steps per node and merge them at the end
- C. Use a timestamp on each step, then sort
- D. Other (please describe)

**Recommendation:** A - Preserve actual execution order.

[Answer]: A. Build the steps list inside the model and tool nodes, preserving the exact order in which operations occur.

Use the existing model_tools.ai_step() helper for every AI call.

Use the existing model_tools.tool_step() helper for every tool call, including failed calls.

Do not invent or manually reconstruct alternative step formats.

For example, when the model requests the claims tool and then returns an answer, the steps should be ordered:

AI call -> Tool call -> AI call

Aggregate input_tokens, output_tokens and total_tokens directly from each model call's usage_metadata.

Do not estimate token counts.

Use distinct names for new internal graph nodes, such as model_node and tools_node, to avoid shadowing the existing ai_step(), tool_step() or tool_reply() helpers.

---

## Assumptions

1. **Staff ID format:** The letter E, uppercase or lowercase, followed by exactly three or four digits, matched as a whole word.

2. **Guard behaviour:** Refuse a message if any detected staff ID differs from the asker's own ID, using case-insensitive comparison.

3. **Refusal wording:** Use the exact title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private."

4. **Security enforcement:** The existing handler.py invokes the guard before the agent. A refused message must result in zero AI calls and zero tool calls.

5. **MCP connection:** The session is already open when answer() is called. Reuse it and preserve the given mcp_runtime.py implementation.

6. **Model helpers:** Use the existing list_tools(), call_model(), call_tool(), tool_reply(), ai_step() and tool_step() helpers without modifying them.

7. **Conversation format:** Preserve Gemini's original response content, including its function-call metadata, in the conversation.

8. **Multiple tool calls:** Execute all tools requested during an eligible model step and return the corresponding tool responses to the model.

9. **Tool failures:** Report tool errors to the model using the provided helpers so the model can respond appropriately.

10. **AI call limit:** MAX_AI_CALLS remains 4. Count AI calls inside the model node and enforce the limit in the conditional edge immediately after that node.

11. **No tools after the limit:** If the fourth model call requests tools, terminate without executing them.

12. **Empty reply:** If the agent reaches the limit without a final answer, return an empty reply string. The existing handler provides the fallback response.

13. **State updates:** All graph state changes must happen inside nodes. Routing edges must not mutate state.

14. **No conversation memory:** Each employee message starts a new conversation. Persistent conversation memory is outside this module's scope.

15. **Token aggregation:** Sum actual input_tokens, output_tokens and total_tokens across all AI calls for the current message.

16. **Steps ordering:** Preserve execution order and use the existing model_tools helpers to build step records.

17. **Tool result structure:** Preserve the documented tool_results structure so handler.py can perform citation enrichment.

18. **Function naming:** Do not shadow the existing model_tools helpers with new internal functions.

19. **Implementation scope:** Modify only guard.py and agent.py to implement refusal_for() and answer(), including any required imports.

20. **Locked regression tests:** Do not change tests/test_module3b.py or existing helper files.

21. **Dependencies:** Preserve langgraph 1.2.16 and all other pinned dependency versions.

22. **API key security:** Keep API keys in .env. Never open, print, log or expose their values.

23. **Out of scope:** Do not implement conversation memory, follow-up questions, YAML allow-lists, receipt handling or additional tools.

All assumptions are approved with the clarifications above.
