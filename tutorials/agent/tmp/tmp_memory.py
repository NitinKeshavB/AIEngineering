# %%
# Load AI providers
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

chat_completion = client.chat.completions.create(
    messages=[
        {"role": "system", "content": "You are a financial assistant that provides investment advice to users."},
        {"role": "user", "content": "What are you tasked to do? "},
    ],
    stream=False,
    temperature=0,
    model="openai/gpt-oss-20b",
)

chat_completion

# print(chat_completion.choices[0].message.content)

chat_completion = client.chat.completions.create(
    messages=[
        {"role": "system", "content": "You are a financial assistant that provides investment advice to users."},
        {"role": "user", "content": "What was my first question?"},
    ],
    stream=False,
    temperature=0,
    model="openai/gpt-oss-20b",
)

print(chat_completion.choices[0].message.content)

# print(chat_completion.choices[0].message.content)

# %%

def create_system_prompt(name):
    return ({
        "role": "system",
        "content": (
            f"You are a personal financial analyst agent for {name}."
            "Use brevity. No more than 100 words at most in your response."
        )
})

prompt = create_system_prompt(name="Kevin")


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



def invoke_model(client, model, system_prompt, message_history=[]):

    # print([system_prompt] + message_history)
    response = client.chat.completions.create(
        model = model,
        messages = [system_prompt] + message_history,
        stream=False,
        temperature=0
    )
    
    content = response.choices[-1].message.content
    ai_message = create_assistant_message(content)
    return content

memory = []

while True:

    user_message = input("Your input: ")
    memory.append(create_user_message(user_message))

    ai_response = invoke_model(client=client, model="openai/gpt-oss-20b", system_prompt=prompt, message_history=memory)

    print(ai_response)

    memory.append(create_assistant_message(ai_response))

# %%
