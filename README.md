## Getting Started

Follow this procedure to get your project set up.

```shell
# Install uv package manager
pip install uv

# Clone the repo
git clone https://github.com/Join-AI-School/AIE-Cohort-202509.git

#### Set up project environment with uv
cd aie-cohort-202509/tutorials
uv venv
uv sync

#### Test script
python agent/start.py
# If you get an output like this, then you are good to go:
# Hello! 👋 How can I assist you with your financial questions or goals today?
```