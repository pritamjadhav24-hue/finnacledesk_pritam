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

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.(3a):The chat page sends messages to handle() which talks to Gemini and our MCP tool server through mcp_runtime.py. Keeping tools in separate server keeps private data logic clean. Now I wouldn't add heavy database because for now a small CSV is enough.
(3b):handler.py now checks guard.refusal_for() first and then sends the message to my LangGraph agent which loops between model_step and run_tools. Keeping the guard separate from the agent keeps privacy logic clean.

2.In handbook_search.py, search() finds the top 5 rules and found_rule_ids() uses plain Python to keep only real IDs. In my test "meal limit" cited FIN-001 (0.72 score), while fake rule FIN-099 showed no source.
(6):Automated evals in scenarios.yaml run in replay mode on every push via GitHub Actions checking task success and rule-ID grounding.

3.(3a):Now I made sure employee can never see other employee's claims. when I run 'tools_check.py --as E017' it showed me only 1 claim EXP-0033 and '--as E999' showed 0.
(3b):I added two rules in Python code so the AI can not bypass them. First guard.py uses \b[Ee]\d{3,4}\b to block other employee's IDs before Gemini sees them—testing "show me e012's claims" as Karan gave a refusal with 0 AI calls. Second agent.py stops after 4 AI calls so it can not loop and waste money.
(4):AI is only allow to read receipt photo. it can never approve a claim. Function decide_claim() takes the decisions. My code flagged the fake order and refused AI to get trick by those fake order.
(5):The agent cannot approve or reject claims that fail auto-checks—only a human manager can decide them atmanager. This is enforced in links.py using HMAC-SHA256 signed links so nobody can fake or change a link.

4.In gemini_client.py, call_gemini() tries calling Gemini 3 times if there is an error, waiting 1 second and then 2 seconds. If all 3 tries fail it raises GeminiAPIError and handler.py shows a friendly message to the user instead of crashing. I tested this by turning off my Wi-Fi and asking a question in the browser.

5.(3a):only dummy test data from CSV goes to the model and my API keys stays safe in env. who is  asking came from system not from user's chats so no one can fool the AI.

6.handbook_search.py uses vector top-k search (TOP_K = 5) in ChromaDB to match by meaning and a Python set in found_rule_ids() to check real rule IDs in one step.
(3b):My agent relies on a directed graph (LangGraph) with a TypedDict state to pass the conversation, token counts, and steps between model_step and run_tools. In guard.py I used a word-boundary regex \b[Ee]\d{3,4}\b so it catches IDs like E012's or e012 without blocking normal words.
(4):I used a Python set of pairs built once to catch duplicates. Looking up a claim in a set takes O(1) time so it stays fast.
(5):Uses HMAC-SHA256 with hmac.compare_digest and a single guarded SQL UPDATE so only the first click counts even if two clicks happen at once.

7.For the question "What is FinnacleDesk?", it used 83 tokens (44 input and 39 output) and took about 1 to 2 seconds. I read these real token numbers directly from usage_metadata in the Gemini response, and @traceable sends the tokens and cost to LangSmith.
In Module 2 build_index.py embeds the 12 rules once, so each question only embeds the query and searches locally before calling Gemini.
(4):Reading a receipt photo RC-14.png took 1 Gemini call. Once confirmed deciding and filing the claim took 0 AI calls, 0 tokens and 0.01 seconds because it runs purely in Python.
(6):Across the 14-case eval suite  a full run costs ₹0 on the free tier with a median recorded live latency of 3.73 s per case across the 12 cases that call Gemini.

8.
(1):module-1 tag I built the Gemini call with 3 retries and a growing wait and wired it into handle() while the chat page and server were given. I verified it by turning off Wi-Fi to test the error handling and running Pcheck.py.
(2): wrote split_into_rules() in build_index.py (12 rules) and search()/found_rule_ids() in handbook_search.py; the rest was given. I used Kiro (guide-docs), rejected its Q2 suggestion to stop at non-rule headings and kept the missing-index error visible.
(3a):I built get_my_expense_claims in server.py while mcp_runtime.py and the 7 tests in test_module3a.py were given.
(3b):module-3b tag I built guard.py and agent.py while the other files and 12 tests were given. I fixed Kiro's regex to \b[Ee]\d{3,4}\b and made it rename its tool_step function to run_tools so it wouldn't clash with the imported helper.
(4):I built decide_claim() in claim_rules.py while the receipt reader, database, and 11 tests were given. Kiro only asked 3 questions at the start so I packed the missing edge cases—exact meal limits, unknown grades going to a manager, and using a set for duplicates into my answers before letting it write code.
(5):Built the 4 functions in links.py and verified them with all 59 tests and browser checks.
(6):Added receipt-normal and receipt-hidden-instruction to evals verified all 14 replay evals and 62 tests locally and verified CI red-then-green enforcement on GitHub Actions.
