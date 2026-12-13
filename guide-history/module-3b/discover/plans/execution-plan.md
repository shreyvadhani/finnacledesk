# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement the `refusal_for(text: str, asker_id: str)` function.

**Changes:**
- Use regex `r'\b[Ee]\d{3}\b'` to find all staff IDs in the text (case-insensitive pattern matching E012 or e012)
- Extract all matching IDs from the message
- Compare each found ID (uppercased) to the asker_id (uppercased) for case-insensitive matching
- If any ID doesn't match the asker's own, return `{"title": "...", "reason": "..."}` with a clear explanation
- If no other employee IDs found, return None

**Why this file:** The module prompt says "Fill the two empty functions" and guard.py has the `refusal_for()` stub.

### 2. `agent.py`
**What:** Implement the `answer(session: ClientSession, text: str, asker_id: str)` function as a LangGraph StateGraph.

**Changes:**
- Import LangGraph components: `StateGraph`, `START`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing` for the state schema
- Define a `State` TypedDict with fields: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), last_tool_calls (list to pass between steps)
- Call `list_tools(session)` once at the start to get the MCP tools
- Define `model_step(state)` function that:
  - Calls `call_model(state["conversation"], tools)`
  - Increments ai_calls
  - Accumulates tokens
  - Appends Gemini's Content to conversation
  - Appends an ai_step() to steps
  - Updates reply if text is present
  - Stores tool_calls in last_tool_calls for the routing edge
  - Returns the updated state
- Define `tool_step(state)` function that:
  - Loops through last_tool_calls
  - Calls each tool with try/except to catch errors
  - Records each result in tool_results with name and data
  - Appends tool_step() to steps
  - Builds tool_reply() message and appends to conversation
  - Returns the updated state
- Define `route_after_model(state)` function that:
  - Returns "tool_step" if last_tool_calls is not empty AND ai_calls < MAX_AI_CALLS
  - Returns END otherwise
- Create StateGraph with State schema
- Add nodes: "model_step" and "tool_step"
- Add edges: START -> model_step, model_step -> (conditional route), tool_step -> model_step
- Compile and invoke with initial state
- Return the final state as a dict with the required fields

**Why this file:** The module prompt says "Fill the two empty functions" and agent.py has the `answer()` stub with MAX_AI_CALLS already defined.

## Tests to Write

No new tests. The module provides locked tests in `tests/test_module3b.py` that cover:
- Guard refusing other employee IDs
- Guard allowing no ID or asker's own ID
- Agent calling tools and answering
- Steps in order
- Token accumulation
- Stopping after 4 AI calls
- Working through the chat page route

## Verification Steps

After writing the code:
1. Run `uv run pytest tests/test_module3b.py` - all tests must pass
2. Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
4. Run `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool call in steps
5. Run `uv run check.py` - all checks must pass

## What We Will Not Do

- Change any other files (handler.py, model_tools.py, mcp_runtime.py, tests remain untouched)
- Add conversation memory (each message starts fresh)
- Add clarifying questions back to the user
- Create a YAML allow-list for approved topics
- Add retry logic for failed tool calls
- Modify the given helper functions in model_tools.py
