# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Create the retry-decorated inner function
- [x] Define an inner function `_make_call()` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This function will create the Gemini client and call `generate_content()`
- [x] **Why inner function:** The `@retry` decorator needs to wrap only the API call itself, not the timing logic. This keeps the retry behavior clean and testable.

### Step 2: Implement the API call in the inner function
- [x] Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object
- [x] **Why this structure:** Matches the exact API pattern specified in the rules and test expectations.

### Step 3: Measure total duration
- [x] At the start of `call_gemini()`, record `start_time = time.time()`
- [x] After getting the response (or catching the error), calculate `duration = time.time() - start_time`
- [x] **Why measure outside the retry loop:** Duration should include all retry waits, as confirmed in the requirements.

### Step 4: Call the inner function with error handling
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] Catch `tenacity.RetryError` specifically
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` on `RetryError`
- [x] **Why RetryError:** Tenacity raises this when all retry attempts are exhausted. It wraps the original exceptions.

### Step 5: Extract the response text
- [x] Get the text with `response.text`
- [x] If `response.text` is None or doesn't exist, use empty string `""`
- [x] Store in variable `reply_text`
- [x] **Why handle None:** The API might return a response with no text in edge cases. Requirements say to return `""` in this case.

### Step 6: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` → map to `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` → map to `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` → map to `total_tokens`
- [x] Build the dict: `usage_metadata = {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
- [x] **Why these exact names:** LangSmith's `@traceable` decorator expects these specific keys to calculate costs.

### Step 7: Return the structured result
- [x] Return dict with three keys: `{"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`
- [x] **Why this structure:** Handler.py expects exactly these keys to build the response shown to users.

## Technical Notes

**Import tenacity:** The module already imports `retry, stop_after_attempt, wait_exponential` from tenacity. We also need to import `RetryError` from tenacity for the error handling.

**Timing precision:** Using `time.time()` gives seconds as a float, which is what the tests expect for the `duration` field.

**Client instantiation:** Creating the client inside the retry loop means each retry gets a fresh client. This is safer than reusing a client that might be in a bad state.

**Error propagation:** Any exception raised during the API call will be caught by tenacity and trigger a retry. After 3 attempts, tenacity raises `RetryError`, which we catch and convert to `GeminiAPIError`.
