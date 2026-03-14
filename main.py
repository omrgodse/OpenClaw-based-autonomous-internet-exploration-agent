import asyncio
import json
from fastapi import FastAPI, WebSocket, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List
import agent

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

active_agents: Dict[str, agent.ResearchAgent] = {}
research_logs: Dict[str, List[str]] = {}

class ResearchRequest(BaseModel):
    founder_name: str

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Autonomous Researcher API"}

@app.post("/research/start")
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    founder_name = request.founder_name
    identifier = founder_name.replace(" ", "_").lower()
    
    if identifier in active_agents and active_agents[identifier].is_running:
        return {"status": "error", "message": "Research already in progress for this person"}
    
    research_logs[identifier] = []
    
    async def on_log(message: str):
        research_logs[identifier].append(message)
        # In a real app, we'd use WebSockets for real-time delivery
        # For simplicity here, the frontend will poll /research/status/{identifier}
    
    res_agent = agent.ResearchAgent(founder_name, on_log=on_log)
    active_agents[identifier] = res_agent
    
    background_tasks.add_task(res_agent.run)
    
    return {"status": "started", "identifier": identifier}

@app.get("/research/status/{identifier}")
async def get_status(identifier: str):
    if identifier not in research_logs:
        return {"status": "error", "message": "Research not found"}
    
    res_agent = active_agents.get(identifier)
    is_running = res_agent.is_running if res_agent else False
    
    # Get current facts and summary from memory
    facts = []
    summary = ""
    search_results = []
    if res_agent:
        facts = [{"category": f.category, "content": f.content} for f in res_agent.memory.state.facts]
        summary = res_agent.memory.state.summary
        search_results = [r.model_dump() for r in res_agent.memory.state.search_results]
    
    return {
        "is_running": is_running,
        "logs": research_logs[identifier],
        "facts": facts,
        "search_results": search_results,
        "summary": summary
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
