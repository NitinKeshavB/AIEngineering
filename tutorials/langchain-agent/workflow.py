#%%
import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
# For system prompt management
from langchain_core.prompts import ChatPromptTemplate
# Load Langchain
from langchain_core.runnables import RunnableConfig, chain
from langchain.chat_models import init_chat_model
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

system_prompt_str = (
    "You are a financial insights advisor, named 'FIA'. Your "
    "role is to provide accurate and insightful financial "
    "recommendations based on the data provided. You should "
    "consider various financial metrics and market conditions "
    "to give the best advice possible. Always ensure your "
    "recommendations are clear, concise, and actionable. "    
)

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

tool = TavilySearch(
    max_results=3,
    search_depth="advanced",
    include_answer=True,
    include_raw_content=False,
)

tool_msgs = tool.invoke("What is the mortgage rate right now?")

#%%
# ---------------------------------------------------------+
# Workflow
# ---------------------------------------------------------+

model_with_tool = model.bind_tools([tool])
llm_chain = prompt | model_with_tool

@chain
def tool_chain(user_input: str, config: RunnableConfig):
    input_ = {"input": user_input}

    ai_msg = llm_chain.invoke(input_, config=config)


    tool_msgs = tool.batch(ai_msg.tool_calls, config=config) # Calling tool

    return llm_chain.invoke({**input_, "messages": [ai_msg, *tool_msgs]}, config=config)

print(tool_chain.invoke("How's the economy doing today?").model_dump())
# %%
