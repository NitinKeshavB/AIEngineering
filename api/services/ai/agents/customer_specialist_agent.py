import os
import json
import sys
from datetime import datetime, UTC
from dotenv import load_dotenv
from IPython.display import Image, display
from dataclasses import dataclass
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END
# Set Tools
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.runtime import get_runtime
from langgraph.checkpoint.memory import MemorySaver
from typing import List, Annotated
from langgraph.checkpoint.redis import RedisSaver
from langchain_core.messages import SystemMessage, AnyMessage







# This ensures that we can run this local script as a standalone and import
# other scripts in our project directory.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


from api.services.bigquery.client import bigquery_client
from api.services.ai.tools.calculator import calculate_dataframe
from api.services.ai.agents.investment_analyst_agent import invoke_investment_analyst_agent
from api.services.ai.memory.handle_memory import truncate_and_summarize

load_dotenv()

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_USER_DATASET_ID")
# REDIS_URL = os.getenv("REDIS_URL")


@dataclass
class ContextSchema:
    user_id: str
    user_name: str
    current_timestamp: str

class State(MessagesState):
    summary: str
    truncated_messages: str
    message_history: List[AnyMessage]



model = init_chat_model(
    "openai/gpt-oss-120b",
    model_provider="groq",
    temperature=0,
    reasoning_format="hidden",
    model_kwargs={"max_completion_tokens": 300}
)



#### define tools ##############
@tool
def tavily_search_tool(query: str):
    """Use this tool to search the web"""
    result = TavilySearch(
        max_results=3,
        search_depth="advanced",
        include_answer=True,
    )
    return result.invoke({"query": query})

@tool
def fetch_user_profile():
    """Fetch user profile data."""
    runtime = get_runtime(ContextSchema)
    project_id = runtime.context.get("project_id", None)
    dataset_id = runtime.context.get("dataset_id", None)
    user_id = runtime.context.get("user_id", None)

    # If any of these are missing, then send an error back
    if not project_id or not dataset_id or not user_id:
        raise ValueError("Missing required context: project_id, dataset_id, or user_id")
    
    sql = f"""select name, email, state, country, asset, credit_score, credit_balance, checking_balance 
    from `{project_id}.{dataset_id}.user_profile` where user_id = '{user_id}' LIMIT 1;"""
    query_job = bigquery_client.query(sql)
    results = query_job.result()
    rows = [dict(row) for row in results]
    print(json.dumps(rows, default=str))
    return json.dumps(rows, default=str)

@tool
def fetch_user_transaction_data():
    """
    Return per-category daily spending for the past 7 days,
    weekly spending for the past 12 weeks,
    and monthly spending for the past 12 months.
    """

    # Fetch context data
    runtime = get_runtime(ContextSchema)
    project_id = runtime.context.get('project_id', None)
    dataset_id = runtime.context.get('dataset_id', None)
    user_id = runtime.context.get('user_id', None)


    if not project_id or not dataset_id or not user_id:
        raise ValueError("Missing required context: project_id, dataset_id, or user_id")

    today = datetime.now(UTC).date()

    # Daily spending (past 7 days)
    daily_sql = f"""
        SELECT
            CAST(DATE(transaction_date) AS STRING) AS day,
            SUM(amount) AS total
        FROM `{project_id}.{dataset_id}.transaction_data`
        WHERE user_id = '{user_id}'
          AND DATE(transaction_date) >= DATE_SUB('{today}', INTERVAL 6 DAY)
        GROUP BY day
        ORDER BY day DESC
    """

    # Weekly spending (past 12 weeks)
    weekly_sql = f"""
        SELECT
            FORMAT_DATE('%Y-%W', DATE(transaction_date)) AS week,
            CAST(MIN(DATE(transaction_date)) AS STRING) AS week_start,
            SUM(amount) AS total
        FROM `{project_id}.{dataset_id}.transaction_data`
        WHERE user_id = '{user_id}'
          AND DATE(transaction_date) >= DATE_SUB('{today}', INTERVAL 11 WEEK)
        GROUP BY week
        ORDER BY week_start DESC
    """

    # Monthly spending (past 12 months)
    monthly_sql = f"""
        SELECT
            FORMAT_DATE('%Y-%m', DATE(transaction_date)) AS month,
            CAST(MIN(DATE(transaction_date)) AS STRING) AS month_start,
            SUM(amount) AS total
        FROM `{project_id}.{dataset_id}.transaction_data`
        WHERE user_id = '{user_id}'
          AND DATE(transaction_date) >= DATE_SUB('{today}', INTERVAL 11 MONTH)
        GROUP BY month
        ORDER BY month_start DESC
    """

    # Run queries
    daily_results = [dict(row) for row in bigquery_client.query(daily_sql).result()]
    weekly_results = [dict(row) for row in bigquery_client.query(weekly_sql).result()]
    monthly_results = [dict(row) for row in bigquery_client.query(monthly_sql).result()]

    return {
        "daily": daily_results,
        "weekly": weekly_results,
        "monthly": monthly_results
    }

@tool
def fetch_category_spending_30d():
    """
    Return total spending per category for the past 30 days,
    including the overall total and the proportion each category takes up.
    """
    runtime = get_runtime(ContextSchema)
    project_id = PROJECT_ID#runtime.context.get('project_id', None)
    dataset_id = DATASET_ID#runtime.context.get('dataset_id', None)
    user_id = 'U001'#runtime.context.get('user_id', None)

    if not project_id or not dataset_id or not user_id:
        raise ValueError("Missing required context: project_id, dataset_id, or user_id")

    today = datetime.now(UTC).date()

    # SQL: Get total per category for past 30 days
    sql = f"""
        SELECT
            category,
            ROUND(SUM(amount),2) AS total
        FROM `{project_id}.{dataset_id}.transaction_data`
        WHERE user_id = '{user_id}'
          AND DATE(transaction_date) >= DATE_SUB('{today}', INTERVAL 29 DAY)
        GROUP BY category
        ORDER BY total DESC
    """

    results = [dict(row) for row in bigquery_client.query(sql).result()]
    overall_total = sum(row["total"] for row in results) if results else 0

    # Add proportion for each category
    for row in results:
        row["proportion"] = round(row["total"] / overall_total, 2) if overall_total else 0        

    return {
        "overall_total": overall_total,
        "categories": results
    }

@tool
def investment_analyst_agent(query: str):
    """Invoke for investment inquiries"""
    # Fetch context data
    runtime = get_runtime(ContextSchema)
    user_id = runtime.context.get('user_id', 'U001')
    user_name = runtime.context.get('user_name', 'Alice')

    # If any of these are missing, then send an error back
    if not user_name or not user_id:
        raise ValueError("Missing required context: project_id, dataset_id, or user_id")

    # invoke_specialist_agent(user_input="What do you know about me?", thread_id="123", user_id="U002", user_name="Bob Jones")
    response = invoke_investment_analyst_agent(
        user_input=query, 
        thread_id="123", 
        user_id=user_id, 
        user_name="Bob Jones",
        current_timestamp=datetime.now().isoformat()
    )
    # Parse response
    analyst_response = response['messages'][-1].content

    return analyst_response

# Declare tools
tools = [
    tavily_search_tool, 
    fetch_user_profile, 
    fetch_user_transaction_data, 
    fetch_category_spending_30d,
    investment_analyst_agent
]


tool_node = ToolNode(tools)

#bind tools to model
model_with_tools = model.bind_tools(tools)

# ---------------------------------------------------------+
# AI Model Client
# ---------------------------------------------------------+

def call_customer_specialist(state):
    # Fetch context data
    name = "Alice"
    current_timestamp = "2023-10-01T12:00:00Z"

    system_prompt_str = f"""
    You are a bank customer specialist for Finora. Your customer is 
    {name}. Your task is to help the user address finance issues and
    provide investment and financial recommendations. 
    Note that today is {current_timestamp}.

    <TOOLS>
    - `fetch_user_profile`: fetch user profile data
    - `fetch_user_transaction_data`: fetch user transaction data
    - `fetch_category_spending_30d`: spending by category in the past 30 days
    - `investment_analyst_agent`: Get stock analysis, stock recommendations and details, and investment analysis and recommendations
    </TOOLS>

    <REQUIREMENTS>
    1/ Do not answer questions not relevant to bank, stock, or investment.
    2/ Keep your response concise
    3/ Be factually accurate
    4/ Be friendly and personable
    5/ Unless the user asks, do not provide a summary of the conversation so far
    6/ fetch the latest data on profile and transaction if relevant
    </REQUIREMENTS>
    """

    system_prompt = {
        "role": "system",
        "content": system_prompt_str
    }
    messages = [system_prompt] + state["messages"]
    response = model_with_tools.invoke(messages)

    return {"messages": [response], "message_history": messages}
# ---------------------------------------------------------+
# Define Graph

builder = StateGraph(MessagesState)
builder.add_node('customer_specialist', call_customer_specialist)
builder.add_node("tools", tool_node)
builder.add_edge(START, 'customer_specialist')
builder.add_conditional_edges("customer_specialist", tools_condition, ["tools", END])
builder.add_edge("tools", "customer_specialist")
graph = builder.compile()



################################


def invoke_specialist_agent(user_input: str, user_id: str):
    context = {"user_id": user_id, 
               "project_id": PROJECT_ID, 
               "dataset_id": DATASET_ID  
               }

    config = {
        "configurable": {
            "thread": "",
            "user_id": user_id
        },
        "recursion_limit": 50
    }

    response = graph.invoke({
        "messages": [("human", user_input)]},
        context=context,
        config=config)

    return response


# if __name__ == "__main__":
#     #print(fetch_user_transaction_data())
#     print(invoke_specialist_agent("whats the stock price of GOOGL ?","U001"))
