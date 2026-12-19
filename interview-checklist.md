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

1. FinnacleDesk splits responsibilities cleanly across four layers: the browser UI (`ui/index.html`), the FastAPI server (`main.py`), the request handler (`handler.py` calling `guard.refusal_for()` first), and the LangGraph `StateGraph` agent (`agent.py`) calling Gemini via `model_tools.call_model()` and MCP tools (`search_handbook`, `get_my_expense_claims`) via `mcp_runtime`. I kept each message stateless without adding conversation memory or a YAML tool allow-list yet, which keeps the loop simple and testable (`12 passed` in `tests/test_module3b.py`).

2. In `handbook_search.py`, `search()` retrieves the top 5 (`TOP_K = 5`) closest passages from the 12-rule Chroma index and scores them as `1 - cosine_distance` clamped to `[0, 1]` (e.g., `FIN-001` scored `0.71` for `"What is my meal limit?"`). Then `found_rule_ids()` uses plain Python (`RULE_ID` regex) to keep only rule IDs that actually appeared in the retrieved passages, stripping out hallucinated IDs like `FIN-099` as verified by `tests/test_module2.py` and the `FIN-099` done check.

3. Tool privacy, cost limits, and claim decisions are enforced in Python code, not prompts: `get_my_expense_claims(ctx)` takes zero model inputs (`_meta` only), `guard.refusal_for()` blocks `\b[eE]\d{3,4}\b` before any AI call (`"Only your own claims"`, `0` AI calls), and `agent.py` stops after `MAX_AI_CALLS = 4`. In Module 4 (`claim_rules.py`), `decide_claim()` is pure Python with no AI calls—the model only reads the receipt, while code checks `FIN-001`, `FIN-003`, and `FIN-008` (so in `labs/four_ways.py`, Way 4 refuses Sneha's prompt-injected receipt instead of approving a ₹48,000 bill like Way 3).

4. In `gemini_client.py`, `call_gemini()` retries any exception up to 3 attempts total using tenacity (`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`, waiting 1s then 2s between attempts). If all 3 attempts fail, it catches `RetryError` and raises `GeminiAPIError`, which `handler.py` catches and turns into a friendly `"I apologize, but I'm having trouble connecting right now..."` reply without exposing internal errors. Verified via `tests/test_module1.py` (`test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`) and the Wi-Fi-off done check, which returned the apology after 3.1 seconds.

5. —

6. In Module 2 (`build_index.py`, `handbook_search.py`), RAG uses top-`k` (`TOP_K = 5`) vector cosine similarity over 12 rule embeddings in Chroma plus a set lookup in `found_rule_ids()` to filter citations in O(1) time. In Module 4 (`claim_rules.py`), `decide_claim()` reads limits from the rule-card decision table and builds a `set` of `(normalized_vendor, expense_date)` pairs once from `earlier_claims` (`" ".join(vendor.split()).upper()`) so each duplicate check (`FIN-008`) is a single O(1) lookup regardless of how many earlier claims exist.

7. Each answer reports real token counts from `response.usage_metadata` (`prompt_token_count` -> `input_tokens`, `candidates_token_count` -> `output_tokens`, `total_token_count` -> `total_tokens`) and total elapsed `duration` measured outside the retry loop, while `@traceable` logs usage to LangSmith for cost tracking. On my `What is FinnacleDesk?` check, it used 44 input / 42 output (86 total) tokens in 5.48s.

8. —