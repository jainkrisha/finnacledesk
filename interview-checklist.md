# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |


## Your notes

1. FinnacleDesk uses FastAPI, Gemini, ChromaDB, MCP and LangGraph. The handler first evaluates a deterministic access guard and then invokes a LangGraph agent that selects tools such as handbook search or expense claims retrieval. In the E017 integration test, the agent retrieved EXP-0033 and generated an answer from the tool result.

2. FinnacleDesk uses RAG to retrieve relevant company finance policies before generating answers. It validates citations against retrieved rule IDs using deterministic Python logic in found_rule_ids(). FIN-001 was retrieved for a meal-limit question, while the fabricated FIN-099 was excluded from citations. This improves grounding but does not guarantee that every generated statement is correct.

3. The get_my_expense_claims MCP tool accepts no model-supplied inputs and obtains employee identity from trusted request metadata through asker_id_from(ctx). The guard in guard.py refuses requests explicitly naming another employee's staff ID before any AI or tool call. The LangGraph agent also enforces a maximum of four AI calls per message to prevent uncontrolled execution and unnecessary API usage.

4. FinnacleDesk uses Tenacity in gemini_client.py to retry failed Gemini API calls up to three attempts in total, with exponential backoff of one and two seconds. If all attempts fail, it raises GeminiAPIError, which the handler converts into a friendly response. The retry behaviour is verified by the regression tests.

5. FinnacleDesk uses synthetic employee, expense claim and finance policy data. Relevant handbook passages and authorized expense claim records may be sent to Gemini as context, while API keys remain private in .env. The employee identity is obtained from trusted request metadata rather than AI-generated tool arguments.

6. FinnacleDesk uses vector embeddings stored in ChromaDB and cosine similarity to retrieve the five most relevant passages from a handbook containing 12 rules. It uses set membership to validate citations, regular expressions to detect staff IDs and a LangGraph state graph to control agent execution. Exponential backoff handles API failures, while the graph enforces a four-call execution limit.

7. FinnacleDesk reads actual token counts from Gemini's usage_metadata instead of estimating them. In Module 1, one request used 44 input tokens and 37 output tokens, totaling 81 tokens in 2.25 seconds; a Module 3b claim request used 1,181 tokens in 3.71 seconds. Agent-based requests require additional model calls and tool context, which can increase cost and latency. LangSmith remote trace uploads currently encounter a permission error, so actual monetary cost has not been verified there.

8. I implemented the Gemini API integration, RAG functions, MCP expense claims tool, and LangGraph agent and security guard using the provided starters. I collaborated with Kiro through the G.U.I.D.E. workflow, reviewed requirements and execution plans, preserved locked regression tests, and saved each completed module using Git tags. I rejected Kiro's recommendation to sort claims by submitted_on because the student guide required expense_date.
