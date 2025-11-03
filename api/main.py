from fastapi import FastAPI
from api.services.ai.agents.customer_specialist_agent import invoke_specialist_agent

app = FastAPI(title = "Finora Application", description = "This is a sample FastAPI application for Finora.", version = "1.0.0")


@app.get("/")
async def health():
    return {"ok": True}

@app.post("/analyze")
async def analyze(request: str, user_id: str):
    response = invoke_specialist_agent(request, user_id=user_id)
    return response