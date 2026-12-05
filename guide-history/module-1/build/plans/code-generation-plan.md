# Code Generation Plan - Module 1: The Gemini Call

## File to Change
`gemini_client.py` — replace the `NotImplementedError` body of `call_gemini()` with the implementation

## Implementation Steps

- [x] **Step 1:** Record the start time using `time.time()` at the beginning of `call_gemini()` for total duration measurement

- [x] **Step 2:** Define an inner function `_make_call()` that creates the Gemini client and calls the API:
  - Create client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Call: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Return the response object

- [x] **Step 3:** Decorate the inner function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle retries

- [x] **Step 4:** Wrap the call to `_make_call()` in try-except:
  - In the try block: call `_make_call()` to get the response
  - In the except block: catch any exception (tenacity's retry exhausted) and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

- [x] **Step 5:** Extract the reply text from the response:
  - Use `response.text` or `""` if it doesn't exist or is None

- [x] **Step 6:** Extract and map the token counts from `response.usage_metadata`:
  - `input_tokens`: `response.usage_metadata.prompt_token_count`
  - `output_tokens`: `response.usage_metadata.candidates_token_count`
  - `total_tokens`: `response.usage_metadata.total_token_count`

- [x] **Step 7:** Calculate duration as `time.time() - start_time`

- [x] **Step 8:** Return the result dict with `reply`, `usage_metadata` (dict with the three token counts), and `duration`

## Verification After Implementation

- [x] Run `uv run pytest tests/test_module1.py` — all tests pass (live test skipped)
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` — prints reply with real token counts
- [x] Run `uv run check.py` — all checks pass
