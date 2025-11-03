#%%
import os
import sys
import json
import datetime
from dotenv import load_dotenv
from IPython.display import Image, display
# Load Langchain
from dataclasses import dataclass
from langgraph.runtime import get_runtime
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END
# Set Tools
from langchain_tavily import TavilySearch

# This ensures that we can run this local script as a standalone and import
# other scripts in our project directory.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
    
from api.services.embedding.embeddings import EmbeddingModel
from api.services.qdrant.client import qdrant_client
from api.services.bigquery.client import bigquery_client
from api.services.ai.tools.calculator import calculate_dataframe
from api.services.ai.rag.retriever import vector_search
from api.services.ai.agents.sql_agent import invoke_sql_agent

load_dotenv()

#%%
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../src/embeddings/multi-qa-mpnet-base-dot-v1"))
embedding_model = EmbeddingModel(MODEL_PATH)


#%%
# ---------------------------------------------------------+
# Set Environment
# ---------------------------------------------------------+

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_USER_DATASET_ID")


#%%
# ---------------------------------------------------------+
# Set Agent State
# ---------------------------------------------------------+

@dataclass
class ContextSchema:
    user_id: str
    user_name: str
    current_timestamp: str


#%%
# ---------------------------------------------------------+
# AI Model Client
# ---------------------------------------------------------+

model = init_chat_model(
    "openai/gpt-oss-120b", 
    model_provider="groq",
    temperature=0,
    # reasoning_effort="",
    reasoning_format="hidden"
)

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

# tavily_search_tool.invoke("How is the market doing?")

@tool
def vector_search_tool(query: str, collection: str):
    """
    Use this tool to get information from two types of collections:
    - 'earnings': 10Q earnings statements for companies
    - 'news': Latest news articles about the company
    Specify the collection type ('earnings' or 'news') when querying.
    """    
    if collection not in ("earnings", "news"):
        raise ValueError("Invalid collection type. Must be 'earnings' or 'news'.")

    result = vector_search(
        client=qdrant_client, 
        query=query,
        embedding_model=embedding_model,
        collection=collection
    )
    return result

# print(vector_search_tool.invoke({"query": "MSFT stock performance", "collection": "earnings"}))

@tool
def fetch_stock_prices(query: str, current_timestamp: str):
    """
    Use this tool to fetch stock prices.
    """
    # # Retrieve context
    # runtime = get_runtime()
    # # Fetch context data    
    # current_timestamp = runtime.context.get('current_timestamp', None)

    response = invoke_sql_agent(
        user_input=query,
        current_timestamp=current_timestamp,
    )
    return response

# Declare tools
tools = [
    tavily_search_tool, 
    vector_search_tool, 
    fetch_stock_prices
]

tool_node = ToolNode(tools)

# Bind tools to model
model_with_tools = model.bind_tools(tools)

#%%
# ---------------------------------------------------------+
# Create customer specialist model node
# ---------------------------------------------------------+

def call_investment_specialist(state: MessagesState):

    # Retrieve context
    runtime = get_runtime()
    # Fetch context data    
    name = runtime.context.get('user_name', None)
    current_timestamp = runtime.context.get('current_timestamp', None)

    system_prompt_str = f"""
You are an Investment Analyst for Finora. Your client is 
{name}. Your task is do investment research and provide recommendations
based on context. Note that today is {current_timestamp}.

<TOOLS>
- `tavily_search_tool`: search the web for the latest news about the economy and companies
- `vector_search_tool`: fetch earnings and news information about a company
- `fetch_stock_prices`: fetch stock prices of company(s)
</TOOLS>

<REQUIREMENTS>
1/ Align with the question asked
2/ Be insightful and actionable
3/ Be factually accurate. DO NOT HALLUCINATE.
4/ Only use the tool you are given!
</REQUIREMENTS>
"""

    system_message = {
        "role": "system",
        "content": system_prompt_str
    }    

    messages = [system_message] + state["messages"]
    response = model_with_tools.invoke(messages)
    return {"messages": [response]}

#%%
# ---------------------------------------------------------+
# Define Graph
# ---------------------------------------------------------+

# Save memory state
memory = MemorySaver()

builder = StateGraph(MessagesState)
# Add nodes
builder.add_node('call_investment_specialist', call_investment_specialist)
builder.add_node("tools", tool_node)
# Add edges
builder.add_edge(START, "call_investment_specialist")
builder.add_conditional_edges("call_investment_specialist", tools_condition, ["tools", END])
builder.add_edge("tools", "call_investment_specialist")

# Compile the graph
graph = builder.compile(checkpointer=memory)
# display(Image(graph.get_graph().draw_mermaid_png()))

#%%
# ---------------------------------------------------------+
# Execute Agent
# ---------------------------------------------------------+

def invoke_investment_analyst_agent(user_input: str, thread_id: str, user_id: str, user_name: str = None, current_timestamp: str = None, recursion_limit: int = 30):

    # Define config
    config = {
        "configurable": {
            "thread_id": thread_id,
            "user_id": user_id,
        },
        "recursion_limit": recursion_limit
    }

    # Define context (store immutable metadata, user ID, DB connections)
    context = {"project_id": PROJECT_ID, "dataset_id": DATASET_ID, "user_id": user_id}
    if user_name is not None:
        context['user_name'] = user_name
    if current_timestamp is not None:
        context['current_timestamp'] = current_timestamp

    # Invoke agent
    response = graph.invoke({
        "messages": [            
            ("human", user_input)
        ]}, 
        context=context, config=config)
    
    return response

#%%
# ---------------------------------------------------------+
# Test Agent
# ---------------------------------------------------------+

# # invoke_specialist_agent(user_input="What do you know about me?", thread_id="123", user_id="U002", user_name="Bob Jones")
# response = invoke_investment_analyst_agent(
#     user_input="should i invest in MSFT vs APPL for better returns?", 
#     thread_id="123", 
#     user_id="U002", 
#     user_name="Bob Jones",
#     current_timestamp=datetime.datetime.now().isoformat()
# )

# response

# # response
# print(response['messages'][-1].content)

