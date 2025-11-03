import os
import sys
import json
from dotenv import load_dotenv
from dataclasses import dataclass
from langgraph.runtime import get_runtime
from langchain_core.tools import tool
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

# This ensures that we can run this local script as a standalone and import
# other scripts in our project directory.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from api.services.bigquery.client import bigquery_client

#%%
# ---------------------------------------------------------+
# Set Environment
# ---------------------------------------------------------+

load_dotenv()

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_COMPANY_DATASET_ID")

#%%
# ---------------------------------------------------------+
# AI Model Client
# ---------------------------------------------------------+

model = init_chat_model(
    "openai/gpt-oss-20b", 
    model_provider="groq",
    temperature=0,
)

#%%
# ---------------------------------------------------------+
# Define Agent State
# ---------------------------------------------------------+

@dataclass
class ContextSchema:
    user_id: str
    user_name: str
    current_timestamp: str

#%%
# ---------------------------------------------------------+
# Define Tools
# ---------------------------------------------------------+

@tool
def get_schema(project_id: str, dataset_id: str):
    """Fetches the table schema"""
    query = f"""
SELECT
table_name,
column_name,
data_type
FROM `{project_id}.{dataset_id}.INFORMATION_SCHEMA.COLUMNS`
ORDER BY table_name, ordinal_position
"""
    query_job = bigquery_client.query(query)
    results = query_job.result()

    results_str = ""
    for row in results:
        json_str = json.dumps(dict(row))
        results_str += ("\n" + json_str)

    return results_str

# get_schema.invoke({"project_id": PROJECT_ID, "dataset_id": DATASET_ID})

@tool
def run_query(query: str):
    """Runs an efficient, valid BigQuery SQL script"""
    query_job = bigquery_client.query(query)
    results = query_job.result()

    results_str = ""
    for row in results:
        json_str = json.dumps(dict(row))
        results_str += ("\n" + json_str)

    return results_str    

# Declare tools
tools = [get_schema, run_query]
tool_node = ToolNode(tools)

# Bind tools to model
model_with_tools = model.bind_tools(tools)


#%%
# ---------------------------------------------------------+
# Define Model Node Functions
# ---------------------------------------------------------+

def call_sql_agent(state: MessagesState):

    # Retrieve context
    runtime = get_runtime()

    system_prompt_str = """
You are a BigQuery SQL agent specialized in running an efficient,
executable SQL script given the input question. The tables you 
need to use are found in. Note that today is: {date}:

project_id={project_id}
dataset_id={dataset_id}

First, take a look at the table schema. Then run a valid query
based on the user input.

<TOOLS>
- `get_schema`: use this to fetch the dataset schema
- `run_query`: run valid query
</TOOLS>

<REQUIREMENTS>
- Always cast datetime field as string in selection
</REQUIREMENTS>

""".format(
    project_id = runtime.context['project_id'],
    dataset_id = runtime.context['dataset_id'],
    date = runtime.context['current_timestamp'],
)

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
builder = StateGraph(MessagesState)
# Add nodes
builder.add_node('call_sql_agent', call_sql_agent)
builder.add_node("tools", tool_node)
# Add edges
builder.add_edge(START, "call_sql_agent")
builder.add_conditional_edges("call_sql_agent", tools_condition, ["tools", END])
builder.add_edge("tools", "call_sql_agent")

# Compile the graph
graph = builder.compile()
# display(Image(graph.get_graph().draw_mermaid_png()))

#%%
# ---------------------------------------------------------+
# Execute Agent
# ---------------------------------------------------------+

def invoke_sql_agent(user_input: str, current_timestamp: str = None, recursion_limit: int = 30):

    # Define config
    config = { "recursion_limit": recursion_limit }

    # Define context (store immutable metadata, user ID, DB connections)
    context = {"project_id": PROJECT_ID, "dataset_id": DATASET_ID}    
    if current_timestamp is not None:
        context['current_timestamp'] = current_timestamp

    # Invoke agent
    response = graph.invoke({
        "messages": [("human", user_input)]}, 
        context=context, config=config)

    return response


#%%
# ---------------------------------------------------------+
# Test SQL Agent
# ---------------------------------------------------------+

print(invoke_sql_agent(
    user_input = "What is the average price the past 60 days of Microsft vs Apple?",
    current_timestamp="2025-10-09"
))

# invoke_sql_agent(
#     user_input = "What's the 7 day moving average of company stock prices the past 20 days?",
#     current_timestamp="2025-10-09"
# )

# %%
