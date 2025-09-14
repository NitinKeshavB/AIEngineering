## Getting Started

- Pre-requisite
    - This tutorial assumes that you have Python and pip already installed in your computer.

- Where to run these commands
    - Open the project folder in VS Code.
    - Open the integrated terminal: View > Terminal (or Ctrl+`).
    - Run the commands in that terminal, starting from your home directory and then the cloned repo as shown.

- OS notes
    - macOS/Linux: the commands below work as written (bash/zsh).
    - Windows (PowerShell): use the same commands except activate the venv with:
        .venv\Scripts\Activate
        For details, see: https://code.visualstudio.com/docs/python/environments#_select-and-activate-an-environment

Open your OS shell terminal and run through these shell commands:

#### Step 1 - Clone the repo
```shell
# Run this in the terminal
git clone https://github.com/Join-AI-School/AIE-Cohort-202509.git
```

#### Step 2 - Install uv package manager

uv is a fast, Rust-based Python packaging tool that handles virtual environments, dependency resolution, and reproducible installs with a single, consistent CLI. It replaces the usual pip + venv + pip-tools workflow and speeds up installs significantly. Alternatives like pip/venv, pip-tools, Poetry, Hatch, or PDM are valid, but we’ll standardize on uv in this class to keep setup simple and consistent.

Install uv with pip.

```shell
# Run this in the terminal (assumes pip is installed)
pip install uv
```

If pip is not installed, install Python (which includes pip) from https://www.python.org/downloads/ and retry.

#### Step 3 - Go to the project directory

```shell
# Run this in the terminal
cd AIE-Cohort-202509
```
When you run `ls` in the terminal, you will see `pyproject.toml` file.
Open this file. You will see the following packages below. We will install
these packages using the `uv` command in step 4.

```text
[project]
name = "tutorials"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "asyncio==4.0.0",
    "bs4>=0.0.2",
    "dotenv>=0.9.9",
    "groq>=0.31.1",
    "ipykernel>=6.30.1",
    "langchain==0.3.27",
    "langchain-community>=0.3.29",
    "langchain-google-genai==2.1.10",
    "langchain-groq>=0.3.8",
    "langgraph==0.6.7",
    "openai>=1.107.2",
]
```

#### Step 4 - Set up project environment with uv

In the terminal, run these commands.

```shell
uv venv                    # This activates Python environment for our project
uv sync                    # This installs the libraries listed in pyproject.toml
source .venv/bin/activate  # This activates the Python environment environment
```

!Note:
You must run this command every time you start a new terminal session for your project. Activating the environment ensures that Python and pip use the packages installed in your project, not the global system packages.
```
source .venv/bin/activate
```

#### Step 5 - Create a .env file

We will be using AI model providers such as Groq, OpenAI, Google. These provides
require API keys. Other external services we will use also require API keys as 
well. We will store the API keys in a `.env` file. 

First create the .env file by running this command in the terminal
```
touch .env
```

Get your Groq API key:
    - Visit https://console.groq.com
    - Sign in, open “API Keys,” click “Create API Key,” and copy the key.

Add it to your .env file and save the .env file:
```
GROQ_API_KEY="sk_................................."
```

#### Step 6 - Test script
```shell
python tutorials/agent/start.py
# If you get an output like this, then you are good to go:
# Hello! 👋 How can I assist you with your financial questions or goals today?
```

## Updating Your Project Directory
To update your repository with the latest changes from GitHub, open your terminal in the project directory and run:

```shell
git pull
```

This command fetches and merges any new commits from the remote repository into your local copy.

After updating the code, you may need to update your Python environment to ensure all dependencies are up to date. Run:

```shell
uv sync
```

This will install or update any packages listed in `pyproject.toml` that have changed since your last sync.

If you add new dependencies to `pyproject.toml`, always run `uv sync` to keep your environment consistent.

Finally, activate your environment and you are ready to go!

```shell
source .venv/bin/activate
```