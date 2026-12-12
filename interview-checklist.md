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
2. Module 2: I used found_rule_ids() in handbook_search.py to check whether the rule IDs mentioned in Gemini's reply were actually present in the retrieved handbook passages. This prevents made-up IDs like FIN-099 from being cited as valid sources.
3. 
4. Module 1: I used a retry mechanism in gemini_client.py that allows up to 3 attempts, with a longer wait after each failure. During testing, Gemini returned a 429 quota error, and after the retries failed, the application showed a friendly connection error instead of crashing.
5. Module 1: The application sends the user's question as message_text along with a system_instruction that guides Gemini's response. The API key is kept in .env and is not included in the request text or printed in logs. This helps protect sensitive credentials.
6. Module 2: The handbook search uses vector embeddings and cosine similarity in ChromaDB to find the closest matching passages to a question. It returns the best available TOP_K results, helping the AI answer using relevant handbook rules instead of relying only on keyword matches.
7. Module 1: In one successful test, Gemini reported 44 input tokens and 38 output tokens, making a total of 82 tokens. The response took 1.38 seconds. These numbers help me understand the API usage and monitor response time. Module 2: The handbook search retrieves relevant passages from ChromaDB before sending them to Gemini. This adds retrieval work to the response process, so I can monitor its effect on response time and token usage.
8. Module 1: I completed Module 1 by implementing the missing Gemini API call in gemini_client.py. I added retries, exponential backoff, actual token usage reporting and response timing. Finally, check.py passed all 7 out of 7 checks. Module 2: I implemented split_into_rules() in build_index.py and search() and found_rule_ids() in handbook_search.py. These functions split the handbook into rules, retrieve relevant passages using vector similarity, and prevent unsupported rule IDs such as FIN-099 from being cited.
