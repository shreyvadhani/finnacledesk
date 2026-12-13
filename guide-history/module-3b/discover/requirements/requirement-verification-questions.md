# Requirement Verification Questions: Module 3b

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Staff ID pattern matching in the guard
Which staff IDs should the guard detect and refuse (when they're not the asker's own)?

**Options:**
A. Only exact uppercase format like E012
B. Both uppercase (E012) and lowercase (e012)
C. Any pattern starting with E followed by digits, including E1 or E12345
D. Only IDs found in employees.csv

**Recommended:** B - Both uppercase and lowercase.

**Why:** The module says "Staff IDs look like E012; people may type them in lower case too (e012)" and the test checks both "E012" and "e012". The standard format is E followed by exactly 3 digits (like E012, E017), and we should catch both cases because employees might type them casually in lowercase.

[Answer]: B

---

## Question 2: What should the guard return for a refusal?
When the guard refuses a message, what structure should it return?

**Options:**
A. A string with the refusal message
B. A dict with keys "title" and "reason"
C. A dict with keys "error" and "message"
D. Raise an exception

**Recommended:** B - A dict with "title" and "reason".

**Why:** The test checks `refusal.get("title")` and `refusal.get("reason")`, and handler.py's `_refusal()` function expects these two keys.

[Answer]: B

---

## Question 3: LangGraph state structure
What should the agent's state TypedDict contain?

**Options:**
A. Only conversation (list of Content objects)
B. conversation, reply, steps, ai_calls, tokens, and tool_results
C. Just the minimum needed: conversation and reply
D. Everything handler.py expects, plus internal counters

**Recommended:** B - All the fields we need to return: conversation, reply, steps, ai_calls, token counts, and tool_results.

**Why:** The agent must return reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results. We need to accumulate these in the state as we go. The conversation (list of Content) holds the messages for Gemini.

[Answer]: B

---

## Question 4: Routing logic after model step
After the model step, when should the agent continue to the tool step versus ending?

**Options:**
A. Continue if tool_calls exist; end otherwise
B. Continue if tool_calls exist AND ai_calls < MAX_AI_CALLS; end otherwise
C. Always continue to tool step, let it decide
D. Continue only on first call, then end

**Recommended:** B - Continue only if the model asked for tools AND we haven't hit the limit yet.

**Why:** The module says "the agent stops after 4 AI calls for one message" and the test verifies this. If we've already made 4 AI calls, we must end even if the model asks for more tools. Otherwise we continue if tools were requested.

[Answer]: B

---

## Question 5: Where to call list_tools()?
When should we call `list_tools(session)` to get the MCP server's tools?

**Options:**
A. Once at the start of answer(), before creating the graph
B. Inside the model step, every time before calling the model
C. Inside a separate "setup" node
D. Outside answer(), at module import time

**Recommended:** A - Once at the start, before creating the graph.

**Why:** The tools don't change during one message, and the session is available from the start. Getting them once is simpler and more efficient. The model needs them for every call, so we can pass them through the state or capture them in the step function's closure.

[Answer]: A

---

## Question 6: How to handle tool call errors
What should happen if call_tool() raises an exception?

**Options:**
A. Let the exception propagate and fail the entire request
B. Catch it, include the error in tool_reply(), and let the model see it
C. Catch it and return a generic error message to the user
D. Retry the tool call automatically

**Recommended:** B - Catch the error, pass it to tool_reply(), and let the model try to recover.

**Why:** The model might be able to explain the problem or suggest contacting the Finance team. `tool_reply()` already handles exceptions: it checks `isinstance(result, Exception)` and formats it as an error response for Gemini. The module doesn't ask for retry logic.

[Answer]: B

---

## Assumptions I'm making

1. **Staff ID format:** Staff IDs are always E followed by exactly 3 digits (E012, E017, etc.). The guard uses a regex like `\b[Ee]\d{3}\b` to find them in the message.

2. **Case-insensitive matching:** The guard treats E012 and e012 as the same ID when checking if it's the asker's own.

3. **Multiple IDs:** If a message mentions multiple staff IDs, the guard refuses if ANY of them (other than the asker's own) is found. For example, "Show me E012 and E013's claims" asked by E017 is refused.

4. **LangGraph compilation:** The graph is compiled once inside answer() with `graph.compile()`, then invoked with the starting state. No checkpointing or persistence is needed for this module.

5. **Tool results format:** tool_results is a list of dicts with keys "name" (tool name) and "data" (the JSON-parsed result or the exception).

6. **Empty reply at limit:** If the agent stops at MAX_AI_CALLS without getting a final answer, the reply field is an empty string (the test checks this: "the model's final text ('

' if it stopped at the limit without one)").

7. **No conversation history:** Each message starts fresh with just the user's question. The module says "Conversation memory... [is] in the full build... not part of this module."

8. **START and END nodes:** LangGraph needs an explicit START and END. The routing edge after the model step returns END when done, otherwise it returns the name of the tool step node.

Please review these questions and assumptions. Write your answer choice on each `[Answer]:` line, or add "Other (please describe)" if none of the options fit.
