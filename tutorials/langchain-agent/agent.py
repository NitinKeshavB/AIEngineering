#%%
import os
import json
import requests
from dotenv import load_dotenv
from IPython.display import Image, display
# For system prompt management
from langchain_core.prompts import ChatPromptTemplate
# Load Langchain
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END
# Set Tools
from langchain_tavily import TavilySearch

load_dotenv()

#%%
# ---------------------------------------------------------+
# AI Model Client
# ---------------------------------------------------------+

model = init_chat_model(
    "openai/gpt-oss-20b", 
    model_provider="groq",
    temperature=0,
)

model.invoke("What is 3 + 3")

#%%
# ---------------------------------------------------------+
# Define Prompt
# ---------------------------------------------------------+

system_prompt_str = """
You are a financial insights advisor, named 'FIA'. Your
role is to provide accurate and insightful financial
recommendations based on the data provided.

REQUIREMENTS:
- Consider various financial metrics and market conditions to give the best advice possible.
- Always ensure your recommendations are clear, concise, and actionable
- Use available tools when they can help answer the query

TOOLS:
- `tavily_search_tool`: use this to search the web
"""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt_str),
        ("placeholder", "{messages}"),
        ("human", "{input}"),
    ]
)

prompt.invoke({"input": "How is the economy doing?"}).to_messages()

#%%
# ---------------------------------------------------------+
# Define Tools
# ---------------------------------------------------------+

@tool
def tavily_search_tool(query: str):
    """Use this tool to search the web"""
    result = TavilySearch(
        max_results=3,
        search_depth="advanced",
        include_answer=True,
    )
    return result.invoke({"query": query})

tavily_search_tool.invoke("What is the mortgage rate right now?")

# Declare tools
tools = [tavily_search_tool]
tool_node = ToolNode(tools)

# Bind tools to model
model_with_tools = model.bind_tools(tools)

#%%
# ---------------------------------------------------------+
# Define Graph
# ---------------------------------------------------------+

# Save memory state
memory = MemorySaver()


def call_model(state: MessagesState):
    messages = state["messages"]
    response = model_with_tools.invoke(messages)
    return {"messages": [response]}

builder = StateGraph(MessagesState)
# Add nodes
builder.add_node('call_model', call_model)
builder.add_node("tools", tool_node)
# Add edges
builder.add_edge(START, "call_model")
builder.add_conditional_edges("call_model", tools_condition, ["tools", END])
builder.add_edge("tools", "call_model")

# Compile the graph
graph = builder.compile(checkpointer=memory)
display(Image(graph.get_graph().draw_mermaid_png()))

#%%
# ---------------------------------------------------------+
# Define Graph
# ---------------------------------------------------------+

config = {
    "configurable": {
        "thread_id": "conversation_1",
        "user_id": "user_123"
    },
    "recursion_limit": 25 # Overwrites the default recursion of 25.
}

response = graph.invoke({
    "messages": [
        ("human", "How is the mortgage market doing right now?")
    ]
}, config)

response = graph.invoke({
    "messages": [
        ("human", "What was my previous question?")
    ]
}, config)

print(response)
# %%
