# Execution Plan - Module 1: The Gemini Call

## What Will Change

**One file changes:**
- `gemini_client.py`: Fill the body of `call_gemini(message_text, system_instruction)` (currently raises `NotImplementedError`)

**What stays the same:**
- All other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, the imports and constants in `gemini_client.py`, and the locked test file `tests/test_module1.py`
- The `@traceable` decorator line above `call_gemini()` remains exactly as given

## Implementation Steps

### Step 1: Set up timing and retry wrapper
Inside `call_gemini()`, record the start time for duration measurement. Define an inner function that will do the actual Gemini call, decorated with `@retry` from tenacity configured for 3 attempts with exponential backoff (`stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`).

**Why an inner function:** We need to measure total duration including retries from outside the retry loop, while the retry decorator needs to wrap only the API call itself.

### Step 2: Create the Gemini client and make the call
Inside the inner retry-wrapped function:
1. Create the client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
2. Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
3. Return the response object

### Step 3: Extract and map the response data
After the (potentially retried) call succeeds:
1. Get the reply text from `response.text`, or `""` if it doesn't exist or is None
2. Read the token counts from `response.usage_metadata`: map `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`
3. Calculate duration as the elapsed time since the start

### Step 4: Handle failure after all retries
Wrap the retry-wrapped call in a try-except. If all 3 attempts fail (tenacity raises its final exception), catch it and raise `GeminiAPIError` with a message like "Failed to reach Gemini after 3 attempts".

### Step 5: Return the result dict
Return `{"reply": ..., "usage_metadata": {...}, "duration": ...}` with the extracted values.

## Tests We Will Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` — all tests must pass (the live test will be skipped without `RUN_LIVE=1`)
2. **Manual CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` — must print a reply with real token counts > 0
3. **Full system check:** `uv run check.py` — all checks must pass

## What We Will Not Do

- Change any imports or the `MODEL_NAME` constant in `gemini_client.py`
- Add logging inside `call_gemini()` (the `@traceable` decorator and handler already log)
- Change the `@traceable` decorator line or its parameters
- Modify `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`
- Add validation for the API key (let the Gemini client's own error propagate and retry)
- Write extra test files (the given tests are sufficient for this module)

## Estimated Scope

One small function body, approximately 20-30 lines of code with error handling and token mapping. The retry logic is handled by the tenacity decorator, and timing is straightforward with Python's `time` module (already imported).
