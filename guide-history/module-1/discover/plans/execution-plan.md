# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of the `call_gemini(message_text, system_instruction)` function.

**Current state:** The function raises `NotImplementedError`. The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator are already in place.

**Changes needed:**
- Create a helper function decorated with `@retry` that calls the Gemini API
- Measure the total duration from function entry to exit
- Extract the answer text (or empty string if none)
- Read token counts from `response.usage_metadata`
- Return a dict with `reply`, `usage_metadata`, and `duration`
- Catch `RetryError` and raise `GeminiAPIError` with a clear message

**Why:** This is the only missing piece. Everything else in FinnacleDesk is already working.

## Tests to Write

No new test files are needed. The existing `tests/test_module1.py` is locked and contains 7 tests that fully specify the expected behavior:
- Returns the answer text
- Returns real token counts
- Sends question and instruction correctly
- Reports call duration
- Retries on failure
- Gives up after 3 attempts
- Live test with real Gemini (skipped unless `RUN_LIVE=1`)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 non-live tests must pass
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts > 0
3. **Integration check:** `uv run check.py` - all 7 checks must pass

## What We Will Not Do

- Modify any files other than `gemini_client.py`
- Change the locked test file `tests/test_module1.py`
- Add logging of the API key or its value
- Estimate or calculate token counts—only use the values from the response
- Add extra features beyond the single-question call (history, images, streaming are for later modules)
- Change library versions in `pyproject.toml`

## Work Breakdown

This is one unit of work:
- **Unit 1:** Implement `call_gemini()` with retry logic, token extraction, and timing

The implementation follows a clear pattern:
1. Start a timer
2. Create a Gemini client with the API key from environment
3. Define an inner function decorated with `@retry` that calls `generate_content()`
4. Call the inner function (tenacity handles retries automatically)
5. Extract text, token counts, and calculate duration
6. Return the structured dict
7. Catch `RetryError` and raise `GeminiAPIError`
