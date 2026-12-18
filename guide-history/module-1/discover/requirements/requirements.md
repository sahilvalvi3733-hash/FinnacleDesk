# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts. The function must retry temporary failures and report timing, so FinnacleDesk can answer reliably and track costs.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
Create a `genai.Client` using the API key from the environment variable `GEMINI_API_KEY`. Call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the existing constant `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

Extract the answer text from the response's `text` attribute. If the response has no text or the text is None, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that a question returns Gemini's text. `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and system instruction are passed correctly.

### FR2: Return real token counts from the response
Read token counts from the response's `usage_metadata` attribute:
- `prompt_token_count` → return as `input_tokens`
- `candidates_token_count` → return as `output_tokens`  
- `total_token_count` → return as `total_tokens`

Never estimate or calculate tokens—always use the values Gemini provides. LangSmith reads these for cost tracking.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned `usage_metadata` dict contains the exact values from the response.

### FR3: Retry failures up to 3 times with exponential backoff
If the Gemini call raises any exception (network error, rate limit, timeout), retry the call. Allow at most 3 attempts in total. Use tenacity's `@retry` decorator with:
- `stop=stop_after_attempt(3)` (try 3 times maximum)
- `wait=wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, 2s, 4s between attempts)

If all 3 attempts fail, catch tenacity's `RetryError` and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful retry. `test_it_gives_up_after_three_attempts` verifies that 3 failures raise `GeminiAPIError` and no more attempts are made.

### FR4: Measure and return total duration
Measure the time from when `call_gemini()` is called until it returns, including all retry waits. Return this as `duration` in seconds (float).

**Test:** `test_it_reports_how_long_the_call_took` verifies that `duration` is a number ≥ 0.

### FR5: Return structured result
Return a dict with three keys:
- `reply` (str): the answer text, or `""` if none
- `usage_metadata` (dict): `{"input_tokens": int, "output_tokens": int, "total_tokens": int}`
- `duration` (float): seconds the call took, including retries

**Test:** All tests check the return structure. `handler.py` uses these keys to build the response shown to the user.

## Guardrails

### G1: Never expose the API key
The key is read from `os.getenv("GEMINI_API_KEY")` only. It must never be:
- Printed to the console or logs
- Written to any file
- Included in error messages

**How enforced:** The code reads the key once to create the client, passing it directly to `genai.Client()`. No logging or printing of the key variable. The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza..."` to verify no keys are staged.

### G2: Preserve the LangSmith tracing decorator
The `@traceable` line above `call_gemini()` must remain unchanged. It sends each call to LangSmith with the model name, tokens, and cost metadata.

**How enforced:** Code review before commit. The decorator is already in place; we only fill the function body below it.

### G3: Keep locked files unchanged
Do not modify `tests/test_module1.py`, `handler.py`, `main.py`, `ask.py`, `check.py`, or files in `ui/`. Only `gemini_client.py` changes.

**How enforced:** Code generation plan specifies only `gemini_client.py`. Finish stage shows staged files before commit.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 7 tests with a fake Gemini client. All must pass (the live test is skipped unless `RUN_LIVE=1`).

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API. The output JSON must include a non-empty `reply` and `usage` with token counts > 0.

3. **Integration check:** `uv run check.py` runs 7 checks including the Gemini API test and handler function test. All must pass.

4. **Key safety:** The command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find no keys in staged files.
