# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex matching
- [x] Define regex pattern `\b[eE]\d{3,4}\b` to match staff IDs (E012, e012, etc.)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Compare each found ID case-insensitively to `asker_id` (convert both to uppercase for comparison)
- [x] If any ID differs from asker_id, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] If no other IDs found (message has no ID, or only the asker's ID), return `None`

## Step 2: Import required modules in agent.py
- [x] Import `TypedDict` from `typing` for state type annotation
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` (for Content type)
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state type in agent.py
- [x] Create a `TypedDict` class named `AgentState` with fields:
  - `conversation`: list (of types.Content objects)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list
  - `tool_results`: list
  - `reply`: str

## Step 4: Implement the model_node function
- [x] Define `async def model_node(state: AgentState) -> AgentState`
- [x] Get tools list once using `await model_tools.list_tools(session)` (session needs to be passed, so adjust signature to include session and asker_id as closures or pass them through state)
- [x] Call `await model_tools.call_model(state["conversation"], tools)`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add returned token counts to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Create step dict using `model_tools.ai_step(state["ai_calls"], result)` and append to `state["steps"]`
- [x] Update `state["reply"]` to the returned `text` if non-empty
- [x] Return the updated state

## Step 5: Implement the tool_node function
- [x] Define `async def tool_node(state: AgentState) -> AgentState`
- [x] Get the last message from `state["conversation"]` (the model's reply with tool calls)
- [x] Extract tool calls from the last message's parts
- [x] For each tool call, call `await model_tools.call_tool(session, call.name, call.args, asker_id)` wrapped in try-except to catch errors
- [x] Record each result (or exception) in a tuple `(call, result_or_error)`
- [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Create step dict using `model_tools.tool_step(call.name, result, seconds)` and append to `state["steps"]` (track time for each call)
- [x] After all tools are called, create tool reply using `model_tools.tool_reply(calls_and_results)` and append to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement the routing function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS` — if true, return `END`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any tool calls — if yes, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build and compile the StateGraph
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add model node: `graph.add_node("model", model_node)`
- [x] Add tool node: `graph.add_node("tools", tool_node)`
- [x] Add edge from START to model: `graph.add_edge(START, "model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model)`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile the graph: `app = graph.compile()`

## Step 8: Implement the answer() function wrapper
- [x] Define initial state with user's message in conversation: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Initialize all counters to 0 and lists to empty
- [x] Since session and asker_id need to be available to the nodes, pass them via closure (define nodes inside answer()) or use functools.partial
- [x] Invoke the compiled graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return the required fields: `reply`, `steps`, `ai_calls`, token counts, `tool_results`

## Step 9: Handle session and asker_id scope
- [x] Since nodes need access to `session` and `asker_id`, define the node functions inside `answer()` where they can access these variables from the enclosing scope
- [x] This avoids needing to pass them through state (which would complicate the type definition)

## Step 10: Test the implementation
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run each of the five success criteria commands
- [x] Fix any errors and re-run tests

## Notes
- State changes happen ONLY inside model_node and tool_node, never in routing function
- The routing function only reads state and returns a string (node name or END)
- Use `await` for all async calls (call_model, call_tool, list_tools)
- Track timing for tool calls using `time.time()` before and after each call
