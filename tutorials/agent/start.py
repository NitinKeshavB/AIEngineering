# Load AI providers
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

chat_completion = client.chat.completions.create(
    messages=[
        {"role": "system", "content": "You are a financial assistant"},
        {"role": "user", "content": "Hello and what you can do for me today?"},
    ],
    stream=False,
    temperature=0,
    model="openai/gpt-oss-20b",
)

print(chat_completion.choices[0].message.content)