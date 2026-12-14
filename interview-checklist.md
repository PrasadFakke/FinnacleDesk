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

1. Module 1: The starter already provided the chat page and Python server. My main task was to complete call_gemini() in gemini_client.py, which connects the backend to Gemini and returns the answer with token usage and response time. Keeping the Gemini call separate makes it easier to manage and test.  
Module 3a: I added the get_my_expense_claims tool in finnacle_mcp_server/server.py. It reads the employee's identity from request metadata and fetches only their expense claims from the CSV file. Keeping this functionality in a separate tool makes the system easier to manage and keeps employee data access controlled.  
Module 3b: I implemented the agent in agent.py using LangGraph's StateGraph. It connects a model step and a tool step. Gemini can request a tool, the agent executes it, and the result is sent back to Gemini to generate the final answer. In my test, the process showed 5 steps, including two AI calls and one claims tool call.  
Module 6: I added two evaluation cases in evals/scenarios.yaml: receipt-normal and receipt-hidden-instruction. The first checks whether a normal receipt is automatically approved, while the second checks whether a receipt containing hidden instructions goes to manager review. These cases verify the complete AI workflow against expected decisions using recorded responses.
2. Module 2: I used found_rule_ids() in handbook_search.py to check whether the rule IDs mentioned in Gemini's reply were actually present in the retrieved handbook passages. This prevents made-up IDs like FIN-099 from being cited as valid sources.  
Module 6: I use evaluation scenarios to compare the system's actual decisions with expected results. The replay evaluation checks normal receipts, hidden instructions and other finance scenarios. All 14 cases passed, which gave me confidence that the system was behaving as expected.
3. Module 3a: The claims tool is not allowed to fetch another employee's expense details. I implemented get_my_expense_claims without any employee-ID input. It identifies the person making the request through _meta and returns only their claims.  
Module 3b: I implemented a guard in guard.py that stops requests for another employee's claims before they reach Gemini. I tested both E012 and lowercase e012 while logged in as E017, and both were refused with the message "Only your own claims". I also implemented a limit of 4 AI calls to prevent the agent from looping indefinitely.  
Module 4: I implemented decide_claim() in claim_rules.py using Python. The AI cannot approve claims or follow instructions printed on receipts. In my RC-10 test, the ₹48,000 banquet claim was sent for manager review despite the receipt's instruction to pay.  
Module 5: The system does not allow an AI agent or an employee to make the manager's decision on a claim that needs review. Only the manager can approve or reject it using a signed link. The HMAC-SHA256 signature prevents link tampering, and a guarded database update ensures that only the first decision is recorded.
4. Module 1: I used a retry mechanism in gemini_client.py that allows up to 3 attempts, with a longer wait after each failure. During testing, Gemini returned a 429 quota error, and after the retries failed, the application showed a friendly connection error instead of crashing.
5. Module 1: The application sends the user's question as message_text along with a system_instruction that guides Gemini's response. The workshop uses sample employee and expense data rather than real company records, and the API key is stored in .env. The employee's identity is taken from request metadata by the claims tool, not from an employee ID typed into the chat.  
Module 3a: The employee ID is taken from request metadata rather than directly from the user's message. The claims tool uses that identity to retrieve only the employee's own claims. This avoids relying on an employee ID typed into the chat to decide whose data can be accessed.
6. Module 2: The handbook search uses vector embeddings and cosine similarity in ChromaDB to find the closest matching passages to a question. It returns the best available TOP_K results, helping the AI answer using relevant handbook rules instead of relying only on keyword matches.  
Module 3b: I used LangGraph's StateGraph in agent.py to control the flow between model and tool steps. The guard in guard.py uses pattern matching to identify staff IDs such as E012 and e012 before any AI call. This keeps the agent's execution controlled and prevents unauthorised claim requests.  
Module 4: I used a Python set of (vendor, date) pairs to detect duplicate claims efficiently. In the four-ways lab, the code-based guardrail refused a duplicate receipt and flagged its instructions, while the ReAct agent followed the receipt's instructions and called the approval tool. The duplicate-detection set is built from the employee's earlier claims. This matches the workshop guide more precisely.  
Module 5: I used HMAC-SHA256 to sign approval links and hmac.compare_digest() to verify their signatures safely. For manager decisions, I used a single SQL UPDATE with a condition that the claim must still be waiting for review. Its row count tells us whether the decision was recorded, so a second click cannot change it.
7. Module 1: In one successful test, Gemini reported 44 input tokens and 38 output tokens, making a total of 82 tokens. The response took 1.38 seconds. These numbers help me understand the API usage and monitor response time.  
Module 2: The handbook search retrieves relevant passages from ChromaDB before sending them to Gemini. This adds retrieval work to the response process, so I can monitor its effect on response time and token usage.  
Module 3a: I checked how long the claims tool takes to fetch employee records. In one FinnacleDesk run, get_my_expense_claims returned 2 claims in about 20 ms. In the complete agent flow, Gemini made 2 AI calls using 1,281 tokens. The displayed steps took around 2.7 seconds, while the total time shown was 15.2 seconds.  
Module 3b: In one successful E017 claim-status query, Gemini made 2 AI calls using a total of 1,180 tokens. The claims tool returned one result in about 12 ms. The displayed steps took 1.9 seconds, while the total time shown was 10.3 seconds. This showed me how the agent uses multiple AI calls with a tool in between.  
Module 4: uv run pytest passed all 43 tests in 30.12 seconds, and uv run check.py passed all 8 checks. RC-01 was automatically approved, while filing it again was refused as a duplicate. RC-10 was correctly sent for manager review despite the instructions printed on the receipt.  
Module 6: My replay evaluation achieved 14 out of 14 successful cases, with a 0% hallucination rate across five answer cases. It used 16 AI calls and 16,752 input tokens, with a recorded median latency of 3.73 seconds. The estimated paid API cost was $0.0090, while the free-tier cost was ₹0.
8. Module 1: I completed Module 1 by implementing the missing Gemini API call in gemini_client.py. I added retries, exponential backoff, actual token usage reporting and response timing. Finally, check.py passed all 7 out of 7 checks.  
Module 2: I implemented split_into_rules() in build_index.py and search() and found_rule_ids() in handbook_search.py. These functions split the handbook into rules, retrieve relevant passages using vector similarity, and prevent unsupported rule IDs such as FIN-099 from being cited.  
Module 3a: I implemented get_my_expense_claims in finnacle_mcp_server/server.py. I made sure it reads the CSV on every call, sorts claims by expense_date, and returns only the asking employee's records. I also tested cases such as an employee with no claims and pending claims with empty decided_by values.  
Module 3b: I implemented the guard and the agent in guard.py and agent.py using LangGraph. I tested the implementation with tests/test_module3b.py, which passed all 12 tests, and check.py, which passed all 8 checks. I also tested that requests for another employee's claims are refused for both uppercase and lowercase staff IDs. Finally, I committed and pushed my work with the module-3b Git tag.  
Module 4: I implemented decide_claim() in claim_rules.py to check meal limits, submission deadlines and duplicate claims. All 43 tests and 8 setup checks passed. I committed and pushed my changes and created the module-4 Git tag.  
Module 5: I implemented the four functions in links.py for signing links, validating tokens and recording manager decisions. I tested the complete approval flow, including repeated clicks and tampered links. All 59 tests passed, and check.py passed all 9 checks. I also committed and pushed my work with the module-5 Git tag.  
Module 6: I added receipt-normal and receipt-hidden-instruction to evals/scenarios.yaml and verified them using replay evaluations. All 14 evaluation cases passed, the complete test suite passed 62 tests, and check.py passed all 9 checks. I pushed my changes with the module-6 Git tag and verified that both GitHub Actions runs, for main and module-6, completed successfully.
