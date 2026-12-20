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

1. **Walk me through your architecture. Why this many parts?**

   FinnacleDesk uses FastAPI, Gemini, ChromaDB, MCP, LangGraph and SQLite. The handler checks the access guard before invoking the LangGraph agent, which selects tools for handbook searches or personal expense claims. Module 4 adds a receipt-processing flow where Gemini extracts receipt information, while Python makes the final claim decision. These components separate AI reasoning, information retrieval, data access and business rules.

2. **How do you know the AI's answer is right?**

   FinnacleDesk uses RAG to retrieve relevant company finance policies before generating answers. It validates citations against retrieved rule IDs using deterministic Python logic in found_rule_ids(). FIN-001 was retrieved for a meal-limit question, while the fabricated FIN-099 was excluded from citations. This improves grounding and traceability, but does not guarantee that every generated statement is correct.

	In Module 6, I added two evaluation scenarios to evals/scenarios.yaml: receipt-normal and receipt-hidden-instruction, verifying automatic approval of a valid receipt and manager review of a receipt containing prompt injection. The evaluation suite achieved 14 of 14 successful cases (100% task success), with a hallucination rate of 0 out of 5 answer cases (0%). These evaluations use recorded Gemini responses in replay mode, enabling repeatable regression testing without additional API calls.

3. **What is the agent not allowed to do, and how is that enforced?**

   The get_my_expense_claims MCP tool accepts no model-supplied inputs and obtains employee identity from trusted request metadata through asker_id_from(ctx). The guard in guard.py refuses requests explicitly naming another employee's staff ID before any AI or tool call, while LangGraph limits execution to four AI calls per message.
	Module 5 introduces human-in-the-loop approval through signed, expiring manager decision links. HMAC-SHA256 prevents undetected modification of the claim ID, decision and expiry. A guarded SQL update ensures that subsequent clicks cannot overwrite an already-recorded decision.

   In Module 4, Gemini extracts receipt information but does not decide whether a claim is approved. The decide_claim() function in claim_rules.py enforces FIN-001, FIN-003 and FIN-008. Duplicate claims and late claims are refused, while claims exceeding the meal limit or having an unknown grade are routed to manager review.

4. **What happens when the model's API fails or limits you?**

   FinnacleDesk uses Tenacity in gemini_client.py to retry failed Gemini API calls up to three attempts in total, with exponential backoff of one and two seconds. If all attempts fail, it raises GeminiAPIError, which the handler converts into a friendly response. The retry behaviour is verified by the Module 1 regression tests.

5. **What data goes to the model, and should it?**

   FinnacleDesk uses synthetic employee records, expense claims, finance policies and receipt images. Relevant handbook passages and authorized expense claim records may be sent to Gemini as context, while API keys remain private in .env. Employee identity is obtained from trusted request metadata rather than model-generated tool arguments. In a production deployment, real financial data would require appropriate authentication, data minimization and privacy controls.

6. **Which data structure or algorithm does your system rely on, and why?**

   FinnacleDesk uses exponential backoff for API retries, vector embeddings and cosine similarity for top-k handbook retrieval, set membership for citation validation, regular expressions for detecting staff IDs, and a LangGraph state graph for bounded agent execution.
	Module 5 implements a claim state machine that permits transitions from manager_review to approved or rejected. It uses HMAC-SHA256 for token authentication, constant-time signature comparison through hmac.compare_digest(), and an atomic conditional SQL UPDATE to enforce the first-click-wins principle.

   Module 4 uses a decision table containing grade-specific meal limits and a submission deadline. Duplicate claims are detected using a set of normalized vendor-date pairs. Building this set takes O(n) time and space, while each membership lookup takes O(1) time on average. The pure decision function uses date arithmetic and explicit rule priorities to produce consistent, testable decisions.

7. **What does one answer cost, and how slow is it?**

   FinnacleDesk reads actual token counts from Gemini's usage_metadata instead of estimating them. In Module 1, one request used 44 input tokens and 37 output tokens, totaling 81 tokens in 2.25 seconds. A Module 3b claim request used 1,181 tokens in 3.71 seconds.

   Agent-based requests can require multiple model calls and additional tool context, increasing latency and token consumption. Module 4 performs the final claim decision using Python rather than an additional AI judgment call. LangSmith remote trace uploads currently encounter a permission error, so actual monetary costs have not been verified there.

	In Module 6, the evaluation report recorded 16 AI calls, 16,752 input tokens and 1,598 output tokens, with an estimated generation cost of $0.0090 for the entire evaluation run, excluding embedding costs. The median recorded live latency was 3.73 seconds across 12 cases that called Gemini. The receipt-normal scenario required one AI call, 1,564 total tokens and 1.55 seconds of recorded live latency, while replay mode incurred no additional Gemini API charges.

8. **What did you build, and how did you work?**

   I implemented the Gemini API integration, RAG functions, MCP expense claims tool, LangGraph agent, security guard and deterministic claim decision engine using the provided starter projects.

   I collaborated with Kiro through the G.U.I.D.E. workflow, reviewed requirements and execution plans, preserved locked regression tests, and documented each implementation in guide-history. I rejected Kiro's recommendation to sort expense claims by submitted_on because the student guide required expense_date.

   In Module 4, I implemented decide_claim() as a pure Python function that separates AI receipt extraction from financial decisions. All 11 Module 4 tests and 43 full regression tests passed during implementation. I used Git commits and module tags to preserve each development milestone.

	In Module 5, I implemented sign(), make_token(), check_token() and record_decision() in links.py, adding signed manager approval links, expiry validation and protection against repeated decisions.
