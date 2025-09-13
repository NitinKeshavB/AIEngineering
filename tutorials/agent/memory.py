#%%
import os
from dotenv import load_dotenv
# Load AI providers
from groq import Groq
from openai import OpenAI

load_dotenv()

#%%
# ---------------------------------------------------------+
# OpenAI
# ---------------------------------------------------------+

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# %%
# ---------------------------------------------------------+
# Define System Prompt
# ---------------------------------------------------------+

def create_system_prompt(name):
    return ({
        "role": "system",
        "content": (
            f"You are a personal financial analyst agent for {name}."
            "Use brevity. No more than 100 words at most in your response."
        )
})

prompt = create_system_prompt(name="Kevin")


# %%
# ---------------------------------------------------------+
# Model Invocation
# ---------------------------------------------------------+

def invoke_model(client, model, system_prompt, message_history=[]):

    response = client.chat.completions.create(
        model = model,
        messages = [system_prompt] + message_history,
        stream=False,
        temperature=0
    )
    
    content = response.choices[-1].message.content
    ai_message = create_assistant_message(content)
    return content


# %%
# ---------------------------------------------------------+
# Create Messages
# ---------------------------------------------------------+

def create_user_message(text):
    return ({
        "role": "user",
        "content": text
    })

def create_assistant_message(text):
    return ({
        "role": "assistant",
        "content": text,
    })


# %%
# ---------------------------------------------------------+
# Run Agent
# ---------------------------------------------------------+

def run_agent():

    # Global memory store
    memory = []

    while True:

        # Prompt user input
        user_message = input("Your input: ")

        # Update message
        memory.append(create_user_message(user_message))

        # Invoke model
        ai_message = invoke_model(
            client=client,
            model="llama-3.3-70b-versatile",
            system_prompt=prompt,
            message_history=memory,
        )
    
        # Print message
        print(f'Assistant: {ai_message}') 

        # Update memory
        memory.append(create_assistant_message(ai_message))
        
if __name__=='__main__':
    run_agent()            

# %%
