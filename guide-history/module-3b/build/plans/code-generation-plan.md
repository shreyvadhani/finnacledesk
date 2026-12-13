# Code Generation Plan: Module 3b

## Steps

### Step 1: Implement the guard function
- [x] Add `import re` at the top of guard.py
- [x] In `refusal_for()`, use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs in the message
- [x] Convert found IDs and asker_id to uppercase for case-insensitive comparison
- [x] Check if any found ID (uppercased) is not equal to asker_id (uppercased)
- [x] If other employee IDs found, return `{"title": "Cannot access other employee data", "reason": "You can only view your own expense claims and information."}`
- [x] If no other IDs found, return `None`

### Step 2: Set up the agent imports and state
- [x] Add imports: `from typing import TypedDict`, `from langgraph.graph import StateGraph, START, END`
- [x] Import helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `from google.genai import types` (already there but confirm)
- [x] Define `State` TypedDict with fields:
  - `conversation: list[types.Content]`
  - `reply: str`
  - `steps: list[dict]`
  - `ai_calls: int`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `tool_results: list[dict]`
  - `last_tool_calls: list` (temporary field to pass tool calls from model step to routing edge)

### Step 3: Get the tools at the start
- [x] At the beginning of `answer()`, call `tools = await list_tools(session)`
- [x] This tools list will be used by the model step

### Step 4: Implement the model step
- [x] Define `async def model_step(state: State) -> State:`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Increment `ai_calls` by 1
- [x] Add result's tokens to `input_tokens`, `output_tokens`, `total_tokens`
- [x] Append `result["content"]` to `conversation`
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to `steps`
- [x] If `result["text"]` is not empty, set `reply = result["text"]`
- [x] Store `result["tool_calls"]` in `last_tool_calls`
- [x] Return the updated state dict

### Step 5: Implement the tool step
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get `tool_calls = state["last_tool_calls"]`
- [x] Create empty list `calls_and_results = []`
- [x] For each call in tool_calls:
  - Try: `result = await call_tool(session, call.name, call.args, asker_id)`
  - Except: `result = exception`
  - Append `(call, result)` to `calls_and_results`
  - Append `{"name": call.name, "data": result}` to `tool_results`
  - Append `tool_step(call.name, result, 0.1)` to `steps` (use 0.1 as placeholder seconds)
- [x] Build `tool_message = tool_reply(calls_and_results)`
- [x] Append `tool_message` to `conversation`
- [x] Clear `last_tool_calls` (set to empty list)
- [x] Return the updated state dict

### Step 6: Implement the routing function
- [x] Define `def route_after_model(state: State) -> str:`
- [x] Check: if `state["last_tool_calls"]` is not empty and `state["ai_calls"] < MAX_AI_CALLS`
  - Return `"tool_step"`
- [x] Otherwise return `END`

### Step 7: Build and compile the graph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Add edge from START: `graph.add_edge(START, "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

### Step 8: Invoke the graph and return result
- [x] Create initial state with:
  - `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
  - All other fields initialized to empty/zero values
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with required fields: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

### Step 9: Run all tests and verification
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI/tool calls
- [x] Run `uv run check.py` and confirm all checks pass
