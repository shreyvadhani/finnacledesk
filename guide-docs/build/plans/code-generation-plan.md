# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and retry decorator
- [X] Import `time` module at the top (already imported, verify it's there)
- [X] Add the `@retry` decorator from tenacity above the function body
- [X] Configure retry: `stop_after_attempt(3)` for maximum 3 attempts
- [X] Configure wait: `wait_exponential(multiplier=1, min=1, max=4)` for 1s, 2s, 4s waits
- [X] Place decorator between `@traceable` and `def call_gemini`

**Why:** Tenacity handles the retry logic automatically. The decorator wraps our function so if any exception occurs, it retries with the exponential backoff we configured.

### Step 2: Start timing
- [X] Record start time using `time.time()` at the beginning of the function
- [X] Store in a variable like `start_time`

**Why:** We need to measure total duration including retries. By capturing the start time before anything else, we include all retry waits and attempts.

### Step 3: Create the Gemini client
- [X] Get API key using `os.getenv("GEMINI_API_KEY")`
- [X] Create client: `client = genai.Client(api_key=...)`

**Why:** The client needs authentication to talk to Gemini. We get the key from environment variables (never hardcoded) as specified in the requirements.

### Step 4: Build the API configuration
- [X] Create config object: `config = types.GenerateContentConfig(system_instruction=system_instruction)`

**Why:** Gemini needs the system instruction to know its role (like "You are FinnacleDesk"). We pass it as a configuration object, not in the message itself.

### Step 5: Call the Gemini API
- [X] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This sends the user's question to Gemini with the right model and instructions. If this fails, tenacity will automatically retry.

### Step 6: Extract the response text
- [X] Get text using `response.text`
- [X] Handle case where text might be missing: use `getattr(response, 'text', '')` or similar to return empty string if no text

**Why:** Sometimes Gemini might return a response with no text. We return empty string rather than crashing, as specified in R1 and G3.

### Step 7: Extract token counts
- [X] Get usage metadata from `response.usage_metadata`
- [X] Read `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [X] Store in variables or directly map to output dictionary

**Why:** These are the real token counts Gemini charged us. LangSmith needs them to calculate cost. We must read them from the response, never estimate them.

### Step 8: Calculate duration
- [X] Get end time: `time.time()`
- [X] Calculate duration: `end_time - start_time`

**Why:** This gives the total seconds including all retries and waits, so users know the real response time.

### Step 9: Build and return the result dictionary
- [X] Create dictionary with three keys:
  - `reply`: the text from step 6
  - `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` mapped from step 7
  - `duration`: the seconds from step 8
- [X] Return the dictionary

**Why:** This format is what handler.py expects and what the tests verify. The usage_metadata structure feeds into LangSmith's cost tracking.

### Step 10: Handle complete failure after retries
- [X] Wrap the entire implementation in a try-except at the outer level (outside or alongside retry logic)
- [X] If tenacity exhausts all retries, it will raise the last exception
- [X] Catch any exception that escapes retries and raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why:** After 3 failed attempts, tenacity stops retrying and raises the last exception. We catch it and convert it to our custom GeminiAPIError so handler.py can show a friendly message to users.

## Technical Notes

**Retry Mechanics:** The `@retry` decorator from tenacity automatically:
- Catches any exception from the function
- Waits according to our exponential backoff (1s, 2s, 4s)
- Re-executes the function up to 3 times total
- If all attempts fail, raises the last exception

**Token Mapping:** Gemini's response uses `prompt_token_count` (what we sent), `candidates_token_count` (what it replied), and `total_token_count` (sum). We map these to `input_tokens`, `output_tokens`, and `total_tokens` for consistency with handler.py's expectations.

**Duration Accuracy:** By measuring time at the very start and very end, we capture the full elapsed time including API calls, retries, and exponential wait periods.
