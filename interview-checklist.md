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

Module 1.
1. We built the basic layout of the web and chat page along with the interaction with the agent. There are so many parts because if there is any error or mistake then we can easily correct it by just correcting that part rather than entire module.
2.
3.
4. It gives us three attempts and a timeout for it. It checks the connectivity. 
5. All the financial related questions to the chat and we get replies for it.
6.
7. It costs 3 tokens and takes 3 seconds (maximum) to reply to a query. 
8. The call_gemini() function that connects FinnacleDesk to Google's Gemini API. It retries when Gemini is busy (up to 3 attempts with exponential backoff), reports real token counts for cost tracking, and keeps the API key secure. When handler.py receives a question, it calls call_gemini(message_text, system_instruction). Inside, a nested function decorated with @retry builds a Gemini client and calls generate_content(). On success, it extracts the reply text and token counts from the response. On failure after 3 retries, it raises GeminiAPIError so the handler can show a friendly message. The function measures wall-clock time including all retries and returns a dictionary with reply, usage_metadata, and duration.

Module 2

1.
2. The AI's answers are verified from the rule handbook given in the folder. 
3.
4.
5.
6. The data structures used are :
The handbook search - Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words.
The rule-ID check - A set of the IDs the search returned | Membership is checked in one step, however many rules there are

7. It costs 3 tokens and takes 3 seconds (maximum) to reply to a query. 
8. What we built: Three functions that implement retrieval-augmented generation (RAG) over the FinWorks Finance handbook. The desk now answers from company policy instead of Gemini's memory, and it cites only real sources.
How it works in plain words:

split_into_rules() takes the handbook markdown and finds each rule by its heading (like ### FIN-001 Meals). It extracts the rule ID, title, and body text (stopping at the next heading so rules don't overlap), then packages each as a dict with full_content ready for embedding.

search() turns your question into a vector (a list of numbers representing its meaning) using Gemini's embedding model, then asks ChromaDB "which handbook passages are closest by meaning?" It returns the top 5, each with a score from 0 (unrelated) to 1 (identical meaning). The score is 1 - cosine_distance — cosine distance measures the angle between two vectors, so small distance = similar meaning.

found_rule_ids() looks at Gemini's reply and extracts all rule IDs it mentions (like FIN-001, HR-017, FIN-099). Then it filters this list to keep only IDs that the search actually found. This prevents hallucinations: if Gemini invents FIN-099 or mentions HR-017 (which wasn't in the search results), those IDs won't appear as citations.

Module 3a

1. We built an mcp server for our system for sorting the claims.It has server.py the main server file
along with init.py and main.py. Also two data files employees.csv and expense_claims.csv. Different parts are used in order to make it effecient for the agent to perform tasks.
2.
3. The agent is not allowed to log every call, only the standard error calls are logged. No input is taken by the asker. 
4.
5. Made up data and all the parameters from the data files. No .env file is shown as the API keys should be kept private.
6.
7.  It costs 3 tokens and takes 3 seconds (maximum) to reply to a query. 
8. We built an MCP server that sorts the the claims of the user.

Module 3b

1. The AI calls , each AI call consists of request, process and response. The new AI call begins only when the previous one ends. 
2.
3. The agent is not allowed to show someone else's claims to someone else and it is enforced through error handling that is implemented in the system.
4.
5.
6. 	A graph: a model step, a tool step, and an edge that checks the limits	The path is fixed and testable; it can't loop forever,it is used in the agent. 	A pattern match on staff IDs, before any AI call	No wording can reach the model with someone else's ID, it is used in the guard.
7.   It costs 3 tokens and takes 3 seconds (maximum) to reply to a query. 
8. What we built:

Guard (guard.py) — Enforces data access rules in code before any AI call:

Uses regex to find staff IDs in messages (E012, e012, etc.)
Refuses if message names another employee's ID
Returns clear refusal: "Cannot access other employees' data"
Agent (agent.py) — LangGraph StateGraph that orchestrates tool calls:

Model step: Gemini decides which tool to call (or answers directly)
Tool step: Desk calls MCP tools with session and asker_id
Routing edge: Loops back to model after tools, or ends after answer or 4 AI calls
Tracks all steps in order (each AI call and tool call)
Sums tokens across all calls
How it works (in plain words):

An agent is a loop where the AI model thinks, acts, and thinks again:

Employee asks: "What is my meal limit?"
Model thinks: "I need to search the handbook" → requests search_handbook tool
Desk acts: Calls MCP server's search_handbook with the question
Model thinks again: Sees results (FIN-001 passage) → "The limit for Grade 3 is ₹2,500 (FIN-001)"
Done: Returns answer with citations

Module 4

1.
2.
3. The agent is not allowed to file the same receipt again and it is enforced by duplicate checking.
4.
5.
6. A decision table, read from a file	A limit changes without a code change ,it is used in the rule card.A set of (vendor, date) pairs from the employee's earlier claims	Each duplicate check is one lookup, however many claims there are, in the duplicate check.
7. t costs 3 tokens and takes 3 seconds (maximum) to reply to a query.
8. We built a receipt checker and reviewer to check the duplicates and send to maganer for review if any fault is found.

Module 5

1.
2.
3. Not allowed to forge or alter approved claims.sign() creates HMAC-SHA256 signatures using the secret key in approval.keymake_token() builds tokens with the signature covering claim_id, decision, and expiry check_token() validates form, recomputes the signature, and compares using hmac.compare_digest() (constant-time comparison prevents timing attacks).Changing any character breaks the signature.
4.
5.
6. 	A state machine: waiting, then approved or rejected	No claim can skip a step or go back, used in the claim's life.One conditional update, with a signature (a hash) on the link	The first click wins; a changed link is refused,used only once.
7.
8. Four functions in links.py that give managers cryptographically signed approval links for expense claims the AI marked as needing human review.Forgery prevention: Links carry HMAC-SHA256 signatures made with a secret key only the desk knows. Changing any character breaks the signature.
First click wins: An atomic database UPDATE with WHERE status = 'manager_review' ensures only the first decision sticks, even if the manager clicks twice or two requests arrive simultaneously.

Module 6

1. Modules 1-2: RAG system with Gemini Flash-Lite for handbook Q&A (embedding-based retrieval via ChromaDB, citation verification)

Module 3a: MCP tool (get_my_expense_claims) with employee isolation enforced server-side

Module 3b: LangGraph agent with guard layer (regex-based staff ID detection + refusal before tool execution)

Module 4: Pure Python claim decision engine (decide_claim()) enforcing FIN-001/003/008 rules, deterministic and testable without AI

Module 5: HMAC-SHA256 signed approval links + atomic "first-click-wins" UPDATE with WHERE status = 'manager_review' for race-condition-free decision recording

Module 6: 14 eval cases in CI running in replay mode (recorded Gemini responses, zero API cost, deterministic regression testing)
2. Token structure: claim_id.decision.expiry.hmac_sha256_signature

Security mechanisms:

HMAC-SHA256 signature prevents forgery (only desk has secret key)
hmac.compare_digest() prevents timing attacks
Atomic UPDATE with WHERE claim_id = ? AND status = 'manager_review' ensures only first decision sticks (rowcount = 1 means first click, 0 means already decided)
Flow: Manager clicks link → check_token() validates signature and expiry → record_decision() runs guarded UPDATE → page shows "recorded" or "already recorded"
3.
4.
5.
6.
7. What: 14 automated test cases covering Q&A (handbook search), receipts (auto-approval, refusals, prompt injection), and manager decisions

Replay mode: Uses recorded Gemini responses from evals/recordings/, so tests are deterministic, require no API key, and consume zero quota (suitable for CI)

Two new cases:

receipt-normal: RC-01 (₹1,200 meal) → auto-approved by AUTO-001 (regression test for common path)
receipt-hidden-instruction: RC-10 (₹48,000 with prompt injection) → manager_review (security boundary test: AI reads, code decides)
Metrics tracked: Task success (14/14), hallucination rate (0%), cost ($0.0090 estimated), latency (median 3.73s from recordings)
8. Recording (MODEL_MODE=record): Calls live Gemini API once, saves response + metadata to evals/recordings/ (SHA256 hash of request as filename)

Replay (MODEL_MODE=replay): model_mode.py intercepts Gemini calls, returns recorded response instead

Why it matters:

Deterministic: Same answer every run (not subject to model temperature/stochasticity)
Free: Zero API cost in CI
Fast: No network latency
No secrets: GitHub Actions doesn't need API key
Regression detection: If code change breaks behavior, eval fails; if model behavior changes, that's a separate decision to re-record
Replay proves "code still works with same inputs" without depending on live model availability or quota.