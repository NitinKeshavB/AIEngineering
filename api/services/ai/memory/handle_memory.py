from typing import Literal, List

from langchain_core.tools import tool
from langchain.chat_models import init_chat_model

import os
import sys
from dotenv import load_dotenv
from langgraph.graph import MessagesState
from langchain_core.messages import AnyMessage, HumanMessage, AIMessage, ToolMessage, SystemMessage

from langchain_core.messages.utils import (
    trim_messages,
    count_tokens_approximately
)

class State(MessagesState):
    summary: str
    truncated_messages: str


summarization_model = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0,
    reasoning_format="hidden",
    reasoning_effort="low",
    max_completion_tokens=300
)

def truncate_messages(messages: list[AnyMessage]):
    messages =  trim_messages(
        messages,
        strategy="last",
        token_counter=count_tokens_approximately,
        max_tokens=1000,
        start_on="human",
        allow_partial=True,
        end_on=("human", "tool"),
    )
    return messages
    
def summarize_messages(messages: List[AnyMessage], prev_summary: str, message_horizon: int):
    """Summarize the conversation so far, using the previous summary as context."""
    # Build the summarization prompt
    if prev_summary:
        prompt = (
            f"Here's a summary of the conversation so far: {prev_summary}\n\n"
            "Update the summary based on the new messages above."
            "Be specific and factual. Only provide bullets. No markdown."
            "NEVER INVOKE ANY TOOL. ONLY SUMMARIZE"
        )            
    else:
        prompt = "Create a summary of the conversation above:"

    # This helps manage the volume of messages that are summarized
    if len(messages) > message_horizon:
        messages = messages[-message_horizon:]

    # Add the prompt as a message
    messages_for_llm = messages + [HumanMessage(content=prompt)]
    # Invoke the summarzation model for a new summary
    llm_summary = summarization_model.invoke(messages_for_llm)

    return llm_summary.content

def truncate_and_summarize(state: State, min_messages_before_summary: int = 5, max_message_length_for_summary: int = 20):

    messages = state["messages"]
    summary = state.get("summary", "")
    truncated_messages = state.get("truncated_messages", "")

    # Truncate messages
    truncated_messages = truncate_messages(messages)

    num_messages = len(messages)
    if num_messages > min_messages_before_summary:
        new_summary = summarize_messages(messages[:-min_messages_before_summary-1], summary, max_message_length_for_summary)
        state["summary"] = new_summary
    
    state["truncated_messages"] = truncated_messages

    return state