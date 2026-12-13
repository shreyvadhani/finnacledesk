"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state that flows through the graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    last_tool_calls: list  # temporary: passes tool calls from model step to routing edge


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the MCP tools once at the start
    tools = await list_tools(session)
    
    # Define the model step: call Gemini, track tokens and steps
    async def model_step(state: State) -> State:
        result = await call_model(state["conversation"], tools)
        
        ai_calls = state["ai_calls"] + 1
        input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
        output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
        total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
        
        conversation = state["conversation"] + [result["content"]]
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        reply = result["text"] if result["text"] else state["reply"]
        last_tool_calls = result["tool_calls"]
        
        return {
            **state,
            "conversation": conversation,
            "reply": reply,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "last_tool_calls": last_tool_calls,
        }
    
    # Define the tool step: execute requested tools, record results
    async def tool_step_node(state: State) -> State:
        tool_calls = state["last_tool_calls"]
        calls_and_results = []
        tool_results = state["tool_results"].copy()
        steps = state["steps"].copy()
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            
            elapsed = round(time.time() - start, 2)
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
            steps.append(tool_step(call.name, result, elapsed))
        
        # Build the tool reply message for Gemini
        tool_message = tool_reply(calls_and_results)
        conversation = state["conversation"] + [tool_message]
        
        return {
            **state,
            "conversation": conversation,
            "steps": steps,
            "tool_results": tool_results,
            "last_tool_calls": [],  # Clear after processing
        }
    
    # Define the routing function: continue to tools or end?
    def route_after_model(state: State) -> str:
        if state["last_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
