
#%%
# Please ensure you have API keys for OpenAI, DeepSeek, and Groq.
# You can obtain them from the following URLs:
# - OpenAI: https://platform.openai.com
# - DeepSeek: https://platform.deepseek.com
# - Groq: https://console.groq.com
# Set these keys in your .env file as OPENAI_API_KEY, DEEPSEEK_API_KEY, and GROQ_API_KEY respectively.

import os
from dotenv import load_dotenv
# Load AI providers
from groq import Groq
from openai import OpenAI

load_dotenv()

#%%
# ---------------------------------------------------------+
# Load OpenAI
# ---------------------------------------------------------+

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

response = client.chat.completions.create(
    model="gpt-4.1-2025-04-14",
    messages=[
        {"role": "system", "content": "You are a financial assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False,
    temperature=0
)

print(response.choices[0].message.content)

# %% 
# ---------------------------------------------------------+
# Groq
# ---------------------------------------------------------+

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

chat_completion = client.chat.completions.create(
    messages=[
        {"role": "system", "content": "You are a financial assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False,
    temperature=0,
    model="openai/gpt-oss-20b",
)

print(chat_completion.choices[0].message.content)

#%%
# ---------------------------------------------------------+
# DeepSeek
# ---------------------------------------------------------+

# client = OpenAI(
#     api_key=os.getenv("DEEPSEEK_API_KEY"),
#     base_url="https://api.deepseek.com"
# )

# response = client.chat.completions.create(
#     model="deepseek-chat",
#     messages=[
#         {"role": "system", "content": "You are a helpful assistant"},
#         {"role": "user", "content": "Hello"},
#     ],
#     stream=False
# )

# print(response.choices[0].message.content)

# %%
