# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry on all exceptions or only specific ones (like network errors, 503 overloaded)?

A. Retry on all exceptions from the API call  
B. Retry only on specific error codes (503, network timeouts)  
C. Retry only on RuntimeError and similar exceptions  
D. Other (please describe)

**Recommended:** A - The tests expect retries on RuntimeError, and in production any transient failure should be retried. This keeps the code simple and resilient.

[Answer]:A

---

## Question 2: What to return when there's no text in the response
If Gemini returns a response but with no text (empty string), should we treat this as an error or return it as-is?

A. Return empty string as the reply  
B. Raise GeminiAPIError  
C. Retry the call  
D. Other (please describe)

**Recommended:** A - The docstring says return "" if there is no text. This handles edge cases gracefully without failing.

[Answer]:A

---

## Question 3: Duration measurement with retries
When measuring call duration, should we include the time spent on failed attempts and their wait periods?

A. Include all time (failed attempts + waits + successful call)  
B. Only measure the final successful call  
C. Measure only the API call time, not the wait time  
D. Other (please describe)

**Recommended:** A - The user needs to know the total time their question took, including retries. This gives an honest view of the system's performance.

[Answer]:A

---

## Question 4: Error message in GeminiAPIError
What should the error message say when all 3 attempts fail?

A. "Gemini API failed after 3 attempts"  
B. Include the last exception's message  
C. "Service temporarily unavailable"  
D. Other (please describe)

**Recommended:** A - Short, clear, and matches the test expectations. The handler will turn this into a friendly message for the user anyway.

[Answer]:A

---

## Assumptions

I'm making these assumptions based on the code and tests:

1. **The `@traceable` decorator stays unchanged** - It's marked as "given" and LangSmith reads the usage_metadata from our return dict.

2. **Token count field names** - The return dict uses `input_tokens`, `output_tokens`, `total_tokens` (as handler.py expects), mapped from the response's `prompt_token_count`, `candidates_token_count`, `total_token_count`.

3. **Wait timing follows exponential backoff** - Using tenacity's `wait_exponential(multiplier=1, min=1, max=4)` means: 1st retry waits 1 second, 2nd retry waits 2 seconds, 3rd retry waits 4 seconds (capped).

4. **No logging of API keys** - The key comes from environment variables only, never printed or logged, as per the rules.

5. **Response text extraction** - We get the text from `response.text` as shown in the FakeClient test fixture.

Please fill in your answers above, or tell me if the assumptions need adjustment.
