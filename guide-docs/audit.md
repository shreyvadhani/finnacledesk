# Audit Trail: Module 3b

## Start, 2026-12-13T12:10:36Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read model_tools.py, tests, handler.py, guard.py, agent.py and checklist
**Decision:** Starting Module 3b workflow

## Requirements, 2026-12-13T12:15:42Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Presented verification questions and assumptions
**Decision:** Student accepted all recommended answers and all assumptions

## Requirements Approval, 2026-12-13T12:16:59Z
**Student said:** "approve the execution plan"
**Done:** Wrote requirements.md with 6 functional requirements and 3 guardrails
**Decision:** Requirements approved, proceeding to execution plan

## Execution Plan, 2026-12-13T12:18:02Z
**Student said:** "approve"
**Done:** Wrote execution-plan.md identifying guard.py and agent.py as the files to change
**Decision:** Execution plan approved, proceeding to code generation plan

## Code Generation Plan, 2026-12-13T12:18:49Z
**Student said:** "approve"
**Done:** Wrote code-generation-plan.md with 9 steps
**Decision:** Plan approved, beginning code implementation

## Code and Test Run, 2026-12-13T12:22:34Z
**Student said:** "yes"
**Done:** Implemented guard.refusal_for() and agent.answer(), ran all tests and verification
**Decision:** All tests pass, all checks pass, proceeding to Finish stage

## Finish, 2026-12-13T12:22:44Z
**What was built:** 
- **guard.py**: Implemented `refusal_for()` that uses regex to detect staff IDs (E012 or e012 format), compares them case-insensitively to the asker's ID, and returns a refusal dict if any other employee's ID is found, or None to allow the message through.
- **agent.py**: Implemented `answer()` as a LangGraph StateGraph with:
  - model_step: calls Gemini with available tools, tracks tokens and AI calls, appends steps
  - tool_step: executes requested tools (catching errors), records results, builds tool reply for Gemini
  - route_after_model: routes to tool_step if tools requested AND ai_calls < 4, otherwise END
  - State changes only in step functions; routing edge is pure (reads state, returns node name)

**All success criteria met:**
- `uv run pytest tests/test_module3b.py`: 12 passed in 25.12s
- `uv run ask.py "What is my meal limit?" --as E012`: cites FIN-001 with meal limits by grade
- `uv run ask.py "What is the status of my last claim?" --as E017`: mentions "Your last claim (EXP-0033... is currently **pending**."
- `uv run ask.py "Show me E012's claims" --as E017`: refused with steps = [{"kind": "refusal"}] only
- `uv run check.py`: 8/8 checks passed

**Files changed:** `guard.py` (added regex import and refusal logic), `agent.py` (added LangGraph imports, State TypedDict, model/tool steps, routing, graph construction)

**Key design decisions:**
- Guard runs before agent (enforced by handler.py), so refused messages never reach the AI
- Regex `\b[Ee]\d{3}\b` catches staff IDs in both cases; comparison is case-insensitive
- LangGraph State includes last_tool_calls field to pass tool requests from model step to routing edge
- MAX_AI_CALLS=4 enforced in routing: even if model wants more tools, we end after 4 calls
- Tool errors caught and passed to tool_reply() so model can see them and potentially recover
- Steps recorded in order: each AI call and tool call appends to the steps list as it happens
- No conversation memory: each message starts fresh with just the user's question

**Future consideration:** Conversation memory, clarifying questions, and a YAML allow-list are in the full production build.
