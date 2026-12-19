"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list  # list of types.Content
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list
    tool_results: list
    reply: str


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
    # Get the tools list once before invoking the graph
    tools = await model_tools.list_tools(session)
    
    # Define the model node inside answer() so it can access session, asker_id, and tools
    async def model_node(state: AgentState) -> AgentState:
        """Call the AI model with the conversation and tools."""
        result = await model_tools.call_model(state["conversation"], tools)
        
        # Append the model's reply to conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Sum tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Record the step
        state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
        
        # Update reply to the text from this call (even if empty)
        state["reply"] = result["text"]
        
        return state
    
    # Define the tool node
    async def tool_node(state: AgentState) -> AgentState:
        """Call the requested tools and add their results to conversation."""
        # Get the last message (the model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start_time = time.time()
            try:
                result = await model_tools.call_tool(session, call.name, call.args or {}, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start_time, 2)
            
            # Record in tool_results
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Record the step
            state["steps"].append(model_tools.tool_step(call.name, result, seconds))
            
            # Keep for tool reply
            calls_and_results.append((call, result))
        
        # Append tool reply to conversation
        state["conversation"].append(model_tools.tool_reply(calls_and_results))
        
        return state
    
    # Define the routing function
    def route_after_model(state: AgentState) -> str:
        """Route to tools if the model requested them and we haven't hit the limit, otherwise end."""
        # Check if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the model requested tools
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
