# Execution Plan: Module 3b

## Files to change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**How:** Use regex `\b[eE]\d{3,4}\b` to find all staff IDs in the text. Compare each one (case-insensitively) to `asker_id`. If any differ, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. Otherwise return `None`.

**Why:** This enforces GR1 (another employee's ID never reaches the model) by refusing the message before any AI call.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.

**How:**
- Define state with: `conversation`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps`, `tool_results`, `reply`
- Create a model node that calls `model_tools.call_model()`, updates conversation, increments `ai_calls`, sums tokens, appends to `steps` with `model_tools.ai_step()`, and updates `reply`
- Create a tool node that calls `model_tools.call_tool()` for each requested tool, records results in `tool_results`, appends to `steps` with `model_tools.tool_step()`, and appends tool reply to conversation with `model_tools.tool_reply()`
- Create a routing edge that checks if the model requested tools AND `ai_calls < MAX_AI_CALLS`; if yes, go to tool node; otherwise END
- After the tool node, always route back to the model node
- Start with the user's message in conversation, compile the graph, and invoke it
- Return the final state as a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

**Why:** This implements FR2 (the agent loop) and enforces GR2 (stops after 4 AI calls) by checking the limit in the routing edge.

## Tests to run

1. `uv run pytest tests/test_module3b.py` — all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI or tool call
5. `uv run check.py` — all checks must pass

## What we will NOT do

- **Conversation memory across messages:** Each message starts fresh. Memory is in the full build.
- **Questions back to the user:** The agent answers from the tools or says it can't answer. No clarification questions.
- **YAML allow-list of approved questions:** The guard only checks for other employees' IDs. A broader policy is in the full build.
- **Custom test files:** We rely on the locked tests; extra tests are optional and not required for this module.
- **Changes to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay as they are.

## Order of work

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run all five test commands
4. Fix any failures
5. Verify all checklist items pass
