#%%
import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
# Load AI providers
from groq import Groq

load_dotenv()

#%%
# ---------------------------------------------------------+
# Load Client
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

def create_tool_message(text, method):

    if method == 'request':
        return ({
            "role": "assistant",
            "content": f"<Tool request {text}>",
        })
    # Tool response
    else:
        return ({
            "role": "assistant",
            "content": f"<Tool response {text}>",
        })

# %%
# ---------------------------------------------------------+
# Define Tools
# ---------------------------------------------------------+


def check_user_asset():
    return 100000

def check_mortgage_rate():
    url = "https://www.navyfederal.org/loans-cards/mortgage/mortgage-rates.html"
    response = requests.get(url)
    response.text
    soup = BeautifulSoup(response.text, "html.parser")
    stats = soup.find('tbody')
    return str(stats)    

def export_analysis(text):
    path = os.path.abspath("analysis.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path

def create_tool_prompt(prompt):

    tool_prompt = ("""
If relevant, use the tool at your disposal. If you choose to use the tool,
consider that your output must be this schema: {"tool": "check_mortgage_rate"}                

<TOOLS>
1/ check_mortgage_rate: choose this to check the current mortgage rate
2/ check_user_asset: assess whether the user has enough in their bank balance
3/ export_analysis: if the user requests, export your analysis
</TOOLS>

<EXAMPLE>
{"tool": "check_mortgage_rate", "arg": null}                
{"tool": "check_user_asset", "arg": null}                
{"tool": "export_analysis", "arg": "Here is my analysis ......"}                
</EXAMPLE>
                   
<REQUIREMENT>                   
- If you use tool, and arg is null, output null, nonetheless
</REQUIREMENT>                   
""")

    prompt['content'] += tool_prompt

    return prompt

prompt_with_tool = create_tool_prompt(prompt)

def tool_selection(select_tool, arg=None):
    tool_list = {
        'check_mortgage_rate': check_mortgage_rate,
        'check_user_asset': check_user_asset,
        'export_analysis': export_analysis,
    }

    func = tool_list[select_tool]

    if arg == None:
        return func()    
    return func(arg)

#print("i am here",prompt_with_tool['content'])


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
            # model="gpt-4.1-2025-04-14",
            model="llama-3.3-70b-versatile",
            system_prompt=prompt_with_tool,
            message_history=memory,
        )

        #print(f"prompt_with_tool - nitin : {prompt_with_tool}")
        # Handle potential tool calls

        print(f'Assistant: {ai_message}')
        try:
            # Create message                
            tool_request = json.loads(ai_message)
            print(f"tool_request -nitin : {tool_request}")
                  
            memory.append(create_tool_message(tool_request, method='request'))

            print(f"Invoking request is: {memory}")
            # Output tool
            tool_output = tool_selection(tool_request['tool'], tool_request['arg'])            
            memory.append(create_tool_message(tool_output, method='response')) 
            print(f"Invoking response is: {memory}")           
        except:
            continue       

        print("prompt_with_tool 2", prompt_with_tool)

        # Invoke model given tool response
        ai_message = invoke_model(
            client=client,
            # model="gpt-4.1-2025-04-14",
            model="openai/gpt-oss-120b",
            # model="llama-3.3-70b-versatile",
            system_prompt=prompt_with_tool,
            message_history=memory,
        )

        print(f'Assistant: {ai_message}')

        # Update memory
        memory.append(create_assistant_message(ai_message))

        print(memory)        
        
if __name__=='__main__':
    run_agent()

# %%
