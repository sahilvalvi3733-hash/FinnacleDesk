# Requirements: Module 3b - The guard and the agent

## Goal
Add an AI agent that decides which tools to call and answers from their results, with two hard guardrails: questions about other employees' claims are refused before any AI call, and the agent stops after 4 AI calls to prevent runaway costs.

## Functional requirements

### FR1: Guard refuses questions about other employees
The guard checks the message text before any AI call. If the message contains a staff ID (pattern `\b[eE]\d{3,4}\b`, like E012 or e012) that differs from the asker's own ID, the guard returns a refusal dict with title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." (without repeating the other person's ID). If the message names only the asker's own ID, or no ID at all, the guard returns None and the message continues to the agent.

**How tested:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks the asker's own ID and no ID both pass. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms a refused message never reaches the model.

### FR2: Agent loop with model and tool steps
The agent is a LangGraph StateGraph with two nodes and one routing edge. The model node calls `model_tools.call_model()` with the conversation and tools, appends the AI reply to conversation, records the step with `model_tools.ai_step()`, updates tokens, and updates the reply if the model gave text. The tool node calls each requested tool with `model_tools.call_tool()`, records each tool's result and step with `model_tools.tool_step()`, and appends a tool reply to conversation using `model_tools.tool_reply()`. The routing edge goes to the tool node if the model asked for tools and fewer than 4 AI calls have been made; otherwise it ends. After the tool node, flow always returns to the model node. The agent calls all helpers via the model_tools module (model_tools.call_model, model_tools.call_tool, model_tools.tool_reply, model_tools.ai_step, model_tools.tool_step).

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks the agent calls `get_my_expense_claims` and returns the answer. `test_the_steps_are_in_the_order_they_happened` checks the step list is `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks token counts sum correctly. `test_two_messages_in_a_row_through_the_chat_page` confirms a fresh MCP connection works for each message.

### FR3: Agent stops after 4 AI calls
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS is 4) before routing to the tool node. If the count reaches the limit, the edge ends the graph immediately, even if the model requested more tools. The final reply is the last text the model gave, or an empty string if it stopped without text.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and confirms `model.calls <= 4` and `result["ai_calls"] <= 4`.

## Guardrails (what must never happen, enforced in code)

### GR1: Another employee's ID never reaches the model
The guard runs in `handler.py` before `agent.answer()` is called. A message naming another employee's ID is refused, and the refusal step is returned immediately. The model is never called, and no tool is run. This prevents any prompt injection or social engineering that might convince the model to override the rule.

**How enforced:** `guard.refusal_for()` uses a regex to find all staff IDs in the message text, compares each (case-insensitively) to `asker_id`, and returns a dict if any differ. `handler.py` returns the refusal before calling `run_with_mcp`.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks `model.calls == 0` and the steps list contains only `["refusal"]`.

### GR2: No message costs more than 4 AI calls
The agent tracks `ai_calls` in state, incrementing it in the model node. The routing edge checks this count after every model call and ends the graph if it reaches MAX_AI_CALLS, even if the model asked for more tools. This hard limit is in code, not in the prompt, so a confused model cannot override it.

**How enforced:** The routing function (the conditional edge) returns END if `state["ai_calls"] >= MAX_AI_CALLS`, which LangGraph honors by stopping the execution. The model node does not check the limit; the edge does.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives a model that always asks for tools 100 times, and checks the agent stops at 4 calls.

## State changes only in nodes
LangGraph ignores state modified in an edge function: only the return value (the next node name) matters. All state changes happen in the model node and the tool node. The routing edge only reads state and returns a string.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks the reply is not empty; an empty reply suggests state was changed in an edge.

## Return value
`agent.answer()` returns a dict with:
- `reply`: the model's final text ("" if it stopped at the limit without text)
- `steps`: a list of dicts from `ai_step()` and `tool_step()`, in the order they happened
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed over all AI calls
- `tool_results`: a list of `{"name": tool name, "data": tool result or exception}`

**How tested:** Every test checks at least one of these fields; `test_the_tokens_are_added_up` checks the token sums match the fake model's usage.
