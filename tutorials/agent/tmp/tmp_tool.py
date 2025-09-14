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

print(prompt_with_tool['content'])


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

        print(ai_message)

        # Handle potential tool calls
        try:
            # Create message                
            tool_request = json.loads(ai_message)        
            memory.append(create_tool_message(tool_request, method='request')) 
            # Output tool
            tool_output = tool_selection(tool_request['tool'], tool_request['arg'])            
            memory.append(create_tool_message(tool_output, method='response'))            
        except:
            continue        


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




# #%%
# import os
# import json
# import requests
# from bs4 import BeautifulSoup
# from dotenv import load_dotenv
# # Load AI providers
# from groq import Groq

# load_dotenv()

# #%%
# # ---------------------------------------------------------+
# # Load Client
# # ---------------------------------------------------------+

# client = Groq(
#     api_key=os.getenv("GROQ_API_KEY")
# )


# # %%
# # ---------------------------------------------------------+
# # Define System Prompt
# # ---------------------------------------------------------+

# def create_system_prompt(name):
#     return ({
#         "role": "system",
#         "content": (
# f"""You are a personal financial analyst agent for {name}.
# Use brevity. No more than 100 words at most in your response.
# If the user inquires about asset, output this: check_user_asset"""
#         )
# })

# prompt = create_system_prompt(name="Kevin")

# # %%
# # ---------------------------------------------------------+
# # Model Invocation
# # ---------------------------------------------------------+

# def invoke_model(client, model, system_prompt, message_history=[]):

#     response = client.chat.completions.create(
#         model = model,
#         messages = [system_prompt] + message_history,
#         stream=False,
#         temperature=0
#     )
    
#     content = response.choices[-1].message.content
#     return content

# # %%
# # ---------------------------------------------------------+
# # Create Messages
# # ---------------------------------------------------------+

# def create_user_message(text):
#     return ({
#         "role": "user",
#         "content": text
#     })


# # %%
# # ---------------------------------------------------------+
# # Define Tools
# # ---------------------------------------------------------+

# def check_user_asset():
#     return 10000

# tool_call_set = {
#     'check_user_asset': check_user_asset,     
# }

# def create_tool_message(text, method):

#     if method == 'request':
#         return ({
#             "role": "assistant",
#             "content": f"<Tool request {text}>",
#         })
#     # Tool response
#     else:
#         return ({
#             "role": "assistant",
#             "content": f"<Tool response {text}>",
#         })
    
# def tool_selection(select_tool, arg=None):
#     tool_list = {
#         'check_user_asset': check_user_asset,
#     }

#     func = tool_list[select_tool]

#     if arg == None:
#         return func()    
#     return func(arg)    


# # %%
# # ---------------------------------------------------------+
# # Run Agent
# # ---------------------------------------------------------+

# # Global memory store
# memory = []

# while True:

#     # Prompt user input
#     user_message = input("Your input: ")

#     # Update message
#     memory.append(create_user_message(user_message))    

#     ai_message = invoke_model(
#         client=client,
#         model="openai/gpt-oss-20b",
#         system_prompt=prompt,
#         message_history=memory
#     )

#     print(ai_message)

#     if 'check_user_asset' in ai_message:
#         tool_request = {'tool': ai_message, 'arg': None}
#         memory.append(create_tool_message(text='ai_message', method='request'))
#         tool_output = tool_selection(tool_request['tool'], tool_request['arg'])            
#         memory.append(create_tool_message(tool_output, method='response'))
#     else:
#         continue

#     print(tool_request)
#     print(tool_output)

#     print(memory)

#     # Invoke model given tool response
#     ai_message = invoke_model(
#         client=client,
#         # model="gpt-4.1-2025-04-14",
#         model="openai/gpt-oss-120b",
#         # model="llama-3.3-70b-versatile",
#         system_prompt=prompt,
#         message_history=memory,
#     )    

#     print(f'Assistant: {ai_message}')













# #%%
# import os
# import json
# import requests
# from bs4 import BeautifulSoup
# from dotenv import load_dotenv
# # Load AI providers
# from groq import Groq

# load_dotenv()

# #%%
# # ---------------------------------------------------------+
# # Load Client
# # ---------------------------------------------------------+

# client = Groq(
#     api_key=os.getenv("GROQ_API_KEY")
# )


# Invoke tools, but how can the agent do this?

# We do need to define the tools 
# Translation from the user inquiry to tool selection 
# 

# def agent_invoke(query):
#     # logic to invoke the agent
#     # #

#     tool_name = query
#     return tool_name

# def calculator():

#     return 'run calculator'

# def write_report():
#     return 'write report'

# tool_call_set = {
#     'calculator': calculator, 
#     'write_report': write_report
# }

# agent_selection = agent_invoke("calculator")

# agent_selection

# tool_call_set[agent_selection]()

# agent_invoke()
