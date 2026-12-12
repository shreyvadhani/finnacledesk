# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini()` to send questions to Google's Gemini API and return the answer with accurate token counts. The function must handle temporary API failures with automatic retries and report how long each call takes, so FinnacleDesk can provide reliable service and track AI usage costs.

## Functional Requirements

### R1: Send question and get answer
The function takes a user's question (message_text) and a system instruction, sends them to Gemini using the specified API client and configuration, and returns Gemini's text response.

**Test:** `test_it_returns_the_answer` verifies the reply text comes back correctly.

### R2: Return real token counts
The function reads three token counts from Gemini's response metadata (prompt tokens, candidate tokens, total tokens) and returns them in the format handler.py expects (input_tokens, output_tokens, total_tokens). These numbers must come directly from the API response, never estimated or invented, because LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts` checks the counts match what Gemini reports. `check.py` verifies a live call returns tokens > 0.

### R3: Measure total call duration
The function measures the total time taken, including any retry attempts and their wait periods, and returns it as a duration in seconds. This tells users how long their question actually took to answer.

**Test:** `test_it_reports_how_long_the_call_took` checks duration is a number >= 0. Manual test with ask.py shows the real time.

### R4: Retry failed calls
If the API call fails (any exception), the function automatically retries. It makes at most 3 attempts total, waiting a bit longer before each retry (1 second, then 2, then 4 - exponential backoff). If all 3 attempts fail, it raises GeminiAPIError with a short message.

**Test:** `test_a_failure_is_retried` checks one failure gets retried. `test_it_gives_up_after_three_attempts` checks that exactly 3 attempts are made before giving up.

### R5: Pass API configuration correctly
The function uses the exact API client and configuration specified: `genai.Client` with the API key from environment variables, calling `generate_content` with the model name, the user's message, and a GenerateContentConfig containing the system instruction.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, message, and instruction are sent correctly.

## Guardrails

### G1: API keys never leave environment variables
The Gemini API key is read from `.env` only. The key must never be printed to console, written to any file, or logged. This protects the key from accidental exposure.

**Enforcement:** The code reads `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. No logging or printing of the key variable occurs.

**Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: LangSmith tracking stays intact
The `@traceable` decorator above the function must remain unchanged. This decorator sends each call to LangSmith with its tokens and cost, which is essential for monitoring AI usage.

**Enforcement:** The decorator line is marked "given" and will not be modified.

**Test:** Manual inspection and the fact that `check.py` verifies LangSmith tracing is configured.

### G3: Handle empty responses gracefully
If Gemini returns a response with no text, the function returns an empty string as the reply rather than failing. This prevents crashes on edge cases.

**Enforcement:** The code checks if response.text exists and returns "" if not.

**Test:** The docstring specifies this behavior. Can be tested by checking return value structure.

## Success Criteria Summary
- All tests in `test_module1.py` pass (live test skipped without RUN_LIVE=1)
- `ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
- `check.py` passes all checks including the Gemini API test
- No API keys appear in any committed files
