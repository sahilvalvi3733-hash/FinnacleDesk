# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names another employee's ID, should the guard match only the exact pattern (letter E followed by digits, like E012), or should it also catch variations like "employee 012" or "staff member 012"?

**Options:**
- **A. Match only the E-prefix pattern (E012, e012)** — simpler, covers the common case, easier to test. **[Recommended]** Matches the examples given.
- B. Match variations like "employee 012" and "staff member 012" — more thorough but adds complexity.
- C. Match any mention of digits that could be an ID — may cause false positives.
- D. Other (please describe)

[Answer]: A — Match the letter E (uppercase or lowercase) followed by 3 or 4 digits as a whole word (\b[eE]\d{3,4}\b), so E012 and e012 are caught without falsely refusing harmless text. Compare case-insensitively against asker_id.

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), should the guard refuse if ANY of them is not the asker's ID, or only if ALL of them are other people?

**Options:**
- **A. Refuse if ANY mentioned ID is not the asker's own** — safest, prevents any cross-employee data access. **[Recommended]** Aligns with the privacy guardrail.
- B. Refuse only if ALL mentioned IDs are other employees — allows comparing with own ID.
- C. Allow as long as the asker's ID is mentioned somewhere — trusts the question is about themselves.
- D. Other (please describe)

[Answer]: A — Refuse if ANY staff ID in the message differs from asker_id (case-insensitive). Return {"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."} (do not repeat the other person's ID). Return None if no other staff ID appears.

---

## Question 3: LangGraph state structure
What should the agent's state dictionary track? The model needs the conversation history, and the return value needs steps and token counts.

**Options:**
- **A. conversation (list of Content), steps (list), ai_calls (int), tokens (dict with input/output/total), tool_results (list)** — covers all test requirements. **[Recommended]** Matches what tests expect.
- B. Only conversation and steps, calculate the rest at the end — simpler state but harder to track.
- C. Add a reply field to state — duplicates what's in conversation.
- D. Other (please describe)

[Answer]: A — Track conversation (list of Content), ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results, and reply in state. Change state ONLY inside the model and tool nodes (never in an edge, since LangGraph ignores state modified in edges), and do not add conversation memory across messages.

---

## Question 4: When to stop the agent loop
The agent must stop after 4 AI calls. Should the routing edge check this limit before or after the model step runs?

**Options:**
- **A. Check the count after the model step, before deciding next route** — stops exactly at 4 calls. **[Recommended]** The test expects `model.calls <= 4`.
- B. Check before the model step — stops at 3 calls to avoid going over.
- C. Check in the model step itself — mixes routing logic with the step.
- D. Other (please describe)

[Answer]: A — The model node increments ai_calls in state. The routing edge right after the model node checks that count: go to the tool node ONLY if the model requested tools AND ai_calls < MAX_AI_CALLS (4); otherwise end immediately (without running a 4th tool call). If it stops at the limit without a text answer, reply must be "" (not an old reply). After the tool node, always route back to the model node.

---

## Question 5: Handling tool call errors
If a tool call fails (raises an exception), should the agent pass the error back to the model for it to handle, or stop immediately with an error message?

**Options:**
- **A. Pass the error to the model in the tool reply** — lets the model explain it or suggest next steps. **[Recommended]** The given `tool_step()` already formats errors.
- B. Stop immediately and return an error — simpler but less helpful.
- C. Retry the tool call once — adds complexity.
- D. Other (please describe)

[Answer]: A — Pass tool errors back to the model using the given model_tools.tool_reply() and model_tools.tool_step(). Also use model_tools.list_tools(), call_model(), call_tool(), and ai_step() (do not write a custom Gemini call, and do not name graph node functions the same as imported helpers like tool_step).

---

## Assumptions

1. **The asker_id format is always uppercase** when passed to the functions (e.g., E017), but users may type it in lowercase in messages.
2. **The MCP session is already initialized** when `agent.answer()` is called, as `handler.py` uses `run_with_mcp`.
3. **The tools list stays the same for one message**: we call `list_tools(session)` once at the start, not before each AI call.
4. **A message with no tool calls and no text reply means the model stopped without answering**, which counts as hitting the limit.
5. **The final reply is the last text the model returns**, even if it's empty when the limit is reached.
