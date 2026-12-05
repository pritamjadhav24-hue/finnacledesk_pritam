# Requirement Verification Questions - Module 1

Before writing the requirements, I need clarity on a few design choices:

## Question 1: Error types for retry logic
When should the function retry, and when should it give up immediately?

**A.** Retry on any exception from Gemini (network errors, rate limits, model overload, etc.)  
**B.** Retry only on specific transient errors (503, timeout, connection errors) and fail immediately on client errors (401, 400)  
**C.** Retry on RuntimeError and Exception subclasses only, not on other error types  
**D.** Other (please describe)

**Recommended: A** — The tests use `RuntimeError` for the fake failures, and a real service desk should be generous with retries since most Gemini errors are transient (rate limits, overload). Client errors like bad auth are rare after initial setup.

[Answer]: A. Retry on any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them (exponential backoff). After the last failed attempt, raise GeminiAPIError with a short message such as "Failed to reach Gemini after 3 attempts"; handler.py turns it into the friendly reply.

---

## Question 2: What to return when the response has no text?
Gemini might return a response object but with an empty `.text` field (blocked by safety filters, for example).

**A.** Return `reply: ""` (empty string) and the token counts as usual  
**B.** Raise `GeminiAPIError` because there's no useful answer  
**C.** Return `reply: None` to signal "no text"  
**D.** Other (please describe)

**Recommended: A** — The docstring says `reply: the answer's text ("" if there is none)`, so an empty string is the specified behavior. The handler can decide what to show the employee.

[Answer]:A. Return the empty string "" as it is. Always read the real token counts from the response's usage_metadata (never estimate them) and map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens.

---

## Question 3: Should `call_gemini()` log what it's doing?
Should the function log retry attempts, timing, or errors?

**A.** Yes, log each retry attempt and the final result at INFO level  
**B.** Yes, log only errors at ERROR level  
**C.** No logging inside `call_gemini()`; the handler and LangSmith already track calls  
**D.** Other (please describe)

**Recommended: C** — The file already sets up a logger, but the `@traceable` decorator sends everything to LangSmith, and `handler.py` logs the results. Adding more logs here would be redundant. Keep the function focused.

[Answer]:C. No extra logging inside call_gemini(). The @traceable line already traces each call, and nothing logs the API key or settings.

---

## Question 4: Duration measurement with retries
How should `duration` be measured when there are retries?

**A.** Total wall-clock time from first attempt to final success or failure, including wait times between retries  
**B.** Sum of only the actual API call times, excluding wait times  
**C.** Time of only the last (successful) attempt  
**D.** Other (please describe)

**Recommended: A** — The docstring says "the seconds the call took, including any retries," which means total elapsed time. This tells the employee and LangSmith how long they actually waited.

[Answer]:A. Yes, measure the total wall-clock time including the retries and waits, as the docstring says.

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **Tenacity decorator placement**: The `@retry` decorator from tenacity goes directly above the function body (inside `call_gemini`), not on `call_gemini` itself, because we need to measure total duration including retries from outside the retry loop.

2. **Response structure**: The Gemini response object will have `.text` for the reply and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` attributes, as shown in the Google GenAI library documentation.

3. **API key presence**: The function assumes `GEMINI_API_KEY` exists in `.env`. If it's missing or empty, the Gemini client will raise an error, which will be caught by the retry logic and eventually become a `GeminiAPIError`.

4. **Model availability**: The `MODEL_NAME = "gemini-3.5-flash-lite"` model is available and correct. I will not change it.

Please fill in `[Answer]:` for each question above. If all recommendations look good, you can just write "A, A, C, A" or "All recommended."
