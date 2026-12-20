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

1. **Module 1:** Split out `ui/index.html`, `main.py`, `handler.py` (`handle()`), and `gemini_client.py` (`call_gemini()`). **Module 3a:** Introduced the `get_my_expense_claims` MCP tool (`finnacle_mcp_server/server.py`) over `mcp_runtime.py`. **Module 3b:** Inserted `guard.py` prior to the stateless LangGraph `StateGraph` (`agent.py`) without introducing chat history or a YAML tools allow-list (`12 passed` in `tests/test_module3b.py`). **Module 6:** Introduced automated deterministic replay evaluations (`evals/scenarios.yaml` and `.github/workflows/evals.yml`) that run all `62` tests and `14` evaluations on every GitHub push.

2. **Module 2:** `handbook_search.py` finds the top `5` (`TOP_K = 5`) entries from a `12`-rule Chroma index using `1` minus cosine distance (`FIN-001` had score `0.71` for `"What is my meal limit?"`), and `found_rule_ids()` uses plain Python regex to filter out fake rule IDs such as `FIN-099` (`6 passed, 1 skipped` in `tests/test_module2.py`). **Module 6:** All `14` `MODEL_MODE=replay` evaluation scenarios (including `receipt-normal` and `receipt-hidden-instruction`) passed (`14 of 14`) with `0 of 5` (`0%`) hallucinations, and broken rules are caught in CI.

3. **Module 3a:** `get_my_expense_claims(ctx)` accepts no model inputs and extracts `asker_id` strictly from `_meta` (`E017` sees only `EXP-0033`). **Module 3b:** `guard.refusal_for()` blocks AI calls for patterns matching `\b[eE]\d{3,4}\b` (`"Only your own claims"`, `0` AI calls), and `agent.py` stops after `MAX_AI_CALLS = 4`. **Module 4:** `decide_claim()` (`claim_rules.py`) is pure Python and rejects Sneha's receipt with hidden instructions in `labs/four_ways.py` (unlike Way 3's AI agent, which approved `₹48,000`). **Module 5:** Non-automated claims are protected by HMAC-SHA256-signed links and a single-click guarded SQL `UPDATE` (`EXP-0037` was approved once; the second click was ignored).

4. **Module 1:** `call_gemini()` in `gemini_client.py` retries up to `3` attempts (`1s` then `2s` backoff) when an exception occurs, then catches `RetryError` and raises `GeminiAPIError`. `handler.py` turns that into a polite apology without revealing any underlying errors, confirmed by `tests/test_module1.py` and the Wi-Fi-off done check (`3.1 seconds`).

5. **Module 1:** Only synthetic FinWorks queries and data are sent to Gemini, and neither `GEMINI_API_KEY` nor `LANGSMITH_API_KEY` is ever logged or committed. **Module 3a:** Synthetic `employees.csv` and `expense_claims.csv` are filtered solely by system `_meta` (`asker_id_from(ctx)`), never sourced from user messages.

6. **Module 2:** Top-`k` (`TOP_K = 5`) cosine similarity against `12` rules in Chroma plus a `set` check in `found_rule_ids()`. **Module 3b:** LangGraph `StateGraph` (`model` → edge → `tools`, limited to `MAX_AI_CALLS = 4`) together with a pre-model regex guard (`guard.py`). **Module 4:** A rule-card table and a `set` of `(normalized_vendor, expense_date)` pairs in `claim_rules.py` for O(1) duplicate checks. **Module 5:** A claim state machine (`manager_review` → `approved`/`rejected`) secured by a single guarded SQL `UPDATE` (`rowcount == 1`) and `64`-character HMAC-SHA256 tokens validated using `hmac.compare_digest()` (`9 passed` in `tests/test_module5.py`).

7. **Module 1:** `call_gemini()` reads real `usage_metadata` and total `duration` (`44` input, `42` output, `86` total tokens in `5.48s`) outside retry logic, traced via `@traceable` in LangSmith. **Module 2:** RAG performs one query vectorization and Chroma search followed by one Gemini call. **Modules 3a & 3b:** Tool-using queries make `2` AI calls (`200`/`40`/`240` tokens in `tests/test_module3b.py`), capped at `4`. **Module 4:** Gemini processes the receipt image once while `decide_claim()` runs in pure Python (`0.10s` for `11` tests). **Module 6:** Across all `14` evaluation scenarios (`16` AI calls, `16,752` input and `1,598` output tokens, plus `3` embeddings / `23` input tokens), replay costs `₹0` on free tier (est. `$0.0090` at paid rates) with a `3.73s` median recorded live latency.

8. **Modules 1–6:** Each module's deliverable (`call_gemini`, handbook RAG, `get_my_expense_claims`, `guard` and `agent`, `decide_claim`, `links.py`, and Module 6 evaluations in `evals/scenarios.yaml`) was implemented on the given starters and tagged `module-1` through `module-6`, following Kiro's G.U.I.D.E. workflow with notes saved in `guide-history/`. Where Kiro's suggestions conflicted with the specification, I overruled them—for example, not forwarding raw SDK errors in Module 1 (Q4) and fixing sorting from `submitted_on` to `expense_date` in Module 3a (Assumption 3).