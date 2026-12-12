# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only file that needs code changes. The function is currently just `raise NotImplementedError()`.

**Changes:**
- Create the Gemini client using the API key from environment variables
- Build the API request with the model name, message, and system instruction configuration
- Wrap the API call in retry logic (tenacity decorator or manual retry loop)
- Measure the total duration from start to finish
- Extract the response text and token counts from the API response
- Return a dictionary with reply, usage_metadata, and duration
- Raise GeminiAPIError if all retry attempts fail

## Tests to Run

### Automated Tests
1. **`uv run pytest tests/test_module1.py`** - All 6 unit tests (live test skipped)
   - Verifies the function returns answers, token counts, duration
   - Tests retry behavior on failures
   - Confirms correct API configuration
   
2. **`uv run check.py`** - Full system validation (7 checks)
   - Includes a live Gemini API call test
   - Validates environment settings, endpoints, handler integration

### Manual Test
3. **`uv run ask.py "What is FinnacleDesk?" --as E012`** - Command-line test
   - Confirms real API call works end-to-end
   - Shows actual token counts > 0 in the usage output

## What We Will NOT Do

- **Not changing** `handler.py`, `main.py`, `ask.py`, `check.py`, or `ui/` files - these are marked as "given" and already work
- **Not modifying** `tests/test_module1.py` - this is locked; any additional tests would go in a new file
- **Not changing** the `@traceable` decorator, `MODEL_NAME`, or `GeminiAPIError` class - these are given
- **Not touching** library versions in `pyproject.toml` - these are pinned correctly
- **Not adding** extra features like conversation history, image support, or caching - those are future modules

## Work Summary
This is a single unit of work: implementing one function (`call_gemini`) in one file (`gemini_client.py`). The implementation connects to an external API with retry logic and proper error handling.
