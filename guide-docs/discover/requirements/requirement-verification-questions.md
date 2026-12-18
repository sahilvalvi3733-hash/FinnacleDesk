# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
Should `call_gemini()` retry on **all exceptions** from the Gemini API, or only on specific ones (like rate limiting / 503 errors)?

**Options:**
- A. Retry on all exceptions (network errors, timeouts, rate limits, etc.)
- B. Retry only on 5xx server errors and rate limits
- C. Retry only on specific exceptions like ResourceExhausted or 503
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests use `RuntimeError("503...")` to simulate failures, suggesting we should retry broadly. This makes the desk more resilient to temporary issues.

[Answer]: A

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or None), should we return an empty string `""` or raise an error?

**Options:**
- A. Return empty string `""` and let the handler deal with it
- B. Raise GeminiAPIError("No response text from Gemini")
- C. Retry the call, treating it as a failure
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, explicitly allowing empty strings. The handler can format a proper message if needed.

[Answer]: A

---

## Question 3: Timing measurement
Should `duration` include only the successful call's time, or the total time including all retry waits?

**Options:**
- A. Total time including all retries and waits (from function entry to exit)
- B. Only the final successful call's duration
- C. Sum of all attempt durations, excluding waits
- D. Other (please describe)

**Recommended:** A
**Reason:** From a user perspective, "how long did this take?" means the entire operation. This matches how `handler.py` reports timing to users.

[Answer]: A

---

## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what should the error message say?

**Options:**
- A. "Gemini API unavailable after 3 attempts"
- B. Include the last exception's message, e.g., "Gemini API failed: 503 The model is overloaded"
- C. Just "Gemini API error" (very brief)
- D. Other (please describe)

**Recommended:** A
**Reason:** It's informative but doesn't expose internal details. The handler translates it to a user-friendly message anyway.

[Answer]: A. Also read token counts strictly from response.usage_metadata (prompt_token_count->input_tokens, candidates_token_count->output_tokens, total_token_count->total_tokens), catch tenacity RetryError to raise GeminiAPIError after 3 attempts, keep @traceable and MODEL_NAME unchanged, and never log keys or settings.

---

## Assumptions

1. **API key is always present:** The `.env` file has `GEMINI_API_KEY` set. If it's missing, `genai.Client()` will fail, which is acceptable—the desk can't work without it.

2. **Model name is correct:** `MODEL_NAME = "gemini-3.5-flash-lite"` in the existing code is the right model identifier for the Google GenAI library.

3. **LangSmith metadata:** The `@traceable` decorator automatically reads `usage_metadata` from the returned dict. We just need to include it in our return value with the exact keys LangSmith expects.

4. **No streaming:** The module requires a single complete response, not a streamed one. The `generate_content()` call returns a complete response object.

5. **Single-turn only:** Module 1 handles one question at a time. The `history` parameter exists in the message dict but isn't used yet (noted in `ask.py` comments).

6. **Tenacity configuration:** Using `@retry` decorator is cleaner than manual loops. The decorator will handle the retry logic, and we measure total duration by wrapping the decorated function.
