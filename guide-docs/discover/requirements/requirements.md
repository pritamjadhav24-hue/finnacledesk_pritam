# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can ask Gemini one question, get the answer with real token counts, and retry when Gemini is busy.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
`call_gemini()` creates a Gemini client with the API key from `.env` (`GEMINI_API_KEY`) and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the model, contents, and config match what was passed in.

### FR2: Return the answer text and real token counts
The function returns a dict with:
- `reply`: the text from `response.text`, or `""` if there is none
- `usage_metadata`: a dict with `input_tokens` (from `response.usage_metadata.prompt_token_count`), `output_tokens` (from `candidates_token_count`), and `total_tokens` (from `total_token_count`)—always read from the response, never estimated or invented
- `duration`: the total seconds the call took (wall-clock time including any retries and waits)

**Test:** `test_it_returns_the_answer` checks the reply text. `test_it_returns_the_real_token_counts` verifies the token mapping matches the response's `usage_metadata` exactly. `test_it_reports_how_long_the_call_took` confirms duration is a number >= 0.

### FR3: Retry on failure, then raise GeminiAPIError
If a call to Gemini raises any exception, retry up to 3 attempts in all, waiting 1 second, then 2 seconds between attempts (exponential backoff: `wait_exponential(multiplier=1, min=1, max=4)`). If all 3 attempts fail, raise `GeminiAPIError` with a short message such as "Failed to reach Gemini after 3 attempts".

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies that 3 failures raise `GeminiAPIError` and that exactly 3 attempts were made.

## Guardrails

### G1: The API key never leaves `.env`
The key is read from `os.getenv("GEMINI_API_KEY")` only. The function does not print it, log it, or write it to any file. The given logger setup in `gemini_client.py` already suppresses HTTP library logs that might leak the key.

**Enforcement:** No `print()`, `logger.info()`, or file writes in the function. The `@traceable` decorator is given and does not log the key.

**Test:** Manual inspection of the code and the finish-stage key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: The `@traceable` line stays unchanged
The given `@traceable` decorator sends the call to LangSmith with the model name, tokens, and cost. It must remain exactly as written so LangSmith can track usage.

**Enforcement:** Only the function body changes; the decorator line is not touched.

**Test:** `test_it_returns_the_real_token_counts` indirectly verifies this by checking the token structure that LangSmith reads.

### G3: No changes to given files or locked tests
Only `gemini_client.py` changes (the body of `call_gemini()` only). The imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable`, and all other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) stay as they are.

**Enforcement:** Manual review before staging.

**Test:** Execution plan checklist confirms only `gemini_client.py` changes.

## How Each Requirement is Tested

| Requirement | Automated Test | Manual Check |
|-------------|----------------|--------------|
| FR1: Call with correct parameters | `test_it_sends_the_question_and_the_instruction` | — |
| FR2: Return answer and tokens | `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_reports_how_long_the_call_took` | `uv run ask.py` shows reply and usage |
| FR3: Retry and error handling | `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts` | — |
| G1: Key security | — | Finish-stage key check |
| G2: Decorator unchanged | Implicit in token tests | Code review |
| G3: Only gemini_client.py changes | — | Execution plan checklist |

The live test (`test_live_gemini_answers`) is skipped in normal runs and only runs with `RUN_LIVE=1` to verify against the real Gemini API.
