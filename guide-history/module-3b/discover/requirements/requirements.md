# Requirements: Module 3b - Guard and Agent

## Goal
Add a guard that blocks questions about other employees' claims before any AI call, and add a LangGraph agent that loops between the AI model (which decides which tools to call) and tool execution, enforcing a hard limit of 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR-1: Guard detects and refuses other employee IDs
The guard function scans the message text for staff IDs (pattern: E followed by 3 digits, case-insensitive like E012 or e012). If it finds any ID that is not the asker's own, it returns a refusal with a title and reason. If the message contains no IDs or only the asker's own ID, it returns None and the message proceeds.

**How tested:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" and "show me e012's claims" and "What did E013 claim?" are all refused when asked by E017. `test_the_guard_lets_through_no_id_or_the_askers_own` verifies that messages with no ID or the asker's own ID (E017 or e017) are not refused.

### FR-2: Agent calls tools and answers
The agent is a LangGraph StateGraph with two steps: a model step (which calls Gemini and may request tools) and a tool step (which executes the requested tools). After calling Gemini, if it requests tools and we haven't hit the limit, we execute them and loop back to Gemini. When Gemini provides a text answer (no tool requests), we end and return the reply.

**How tested:** `test_the_agent_calls_the_tool_then_answers` verifies that the agent makes 2 AI calls (first to request the tool, second to answer after seeing the results), calls `get_my_expense_claims`, and returns the final answer.

### FR-3: Steps recorded in order
The agent tracks each AI call and each tool call as a step, in the order they happened. Each step has a kind ("ai", "tool", "search") and details like title, seconds, tokens (for AI) or detail (for tools).

**How tested:** `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a single tool-calling turn.

### FR-4: Token usage accumulated
The agent sums input_tokens, output_tokens, and total_tokens across all AI calls made during the message.

**How tested:** `test_the_tokens_are_added_up` verifies that two AI calls with 100 input / 20 output each result in 200 input, 40 output, 240 total.

### FR-5: Tool results captured
The agent returns a list of tool results, each with the tool name and the data it returned (JSON-parsed) or the exception if it failed.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that `tool_results` contains `get_my_expense_claims` and its data includes the claim ID EXP-0033.

### FR-6: Works through the chat page route
The agent handles multiple messages in a row through the actual HTTP route, each with its own MCP connection in its own event loop.

**How tested:** `test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to `/api/chat` and verifies both return status 200 with the correct answer.

## Guardrails

### GR-1: Refused messages never reach the AI
A message that names another employee's staff ID is refused by the guard before any AI call or tool call happens. The refusal's steps show only a "refusal" step, never an "ai" or "tool" step.

**How enforced:** handler.py calls `guard.refusal_for()` before `agent.answer()`. The guard uses a regex to find staff IDs (case-insensitive) and compares them to the asker's ID.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, verifies `model.calls == 0`, and checks that steps is `["refusal"]` only.

### GR-2: Agent stops after 4 AI calls maximum
The agent enforces MAX_AI_CALLS = 4. After the 4th AI call, even if the model requests more tools, the agent ends. If no final answer was provided, the reply field is an empty string.

**How enforced:** The state tracks `ai_calls`. After the model step increments this counter, the routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another loop. If the limit is reached, it routes to END.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools (tool_turns=100) and verifies that `model.calls <= 4` and `result["ai_calls"] <= 4`.

### GR-3: State changes only in steps
LangGraph ignores state changes made in edges. All updates to reply, steps, tokens, etc. happen inside the model step or tool step nodes. The routing edge only returns a string (the next node name or END); it does not modify state.

**How enforced:** Code design - the routing function is pure, it reads state and returns a node name. All state mutations happen in the step functions.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is present (not empty), which would indicate state being lost if modified in an edge.

## Out of Scope
- Conversation memory across multiple messages (each message starts fresh)
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions or topics
- Retrying failed tool calls
- Pagination or streaming of long answers
