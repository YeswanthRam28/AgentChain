from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import glob
import json
import os
from pathlib import Path

from agents.intent_parser import IntentParser
from engine.trigger_engine import TriggerEngine
from models import TradeRule
from agents.decision_maker import DecisionMaker

app = FastAPI(
    title="AgentChain API",
    description="API for the Autonomous AI Crypto Trading Agent with Proof-of-Reasoning",
    version="2.0.0"
)

# Initialize components
bot = DecisionMaker()
intent_parser = IntentParser()
trigger_engine = TriggerEngine()

class TradeRequest(BaseModel):
    symbol: str

class IntentRequest(BaseModel):
    user_input: str

class TradeResponse(BaseModel):
    status: str
    reasoning_log: Dict[str, Any]
    execution_result: Optional[str] = None
    reasoning_hash: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "AgentChain System Online. V2 Intent-Driven Architecture Active."}

@app.post("/rules/create", response_model=TradeRule)
async def create_rule(request: IntentRequest):
    """
    Phase 1 & 2: Parse Natural Language Intent -> Create Active Rule
    """
    try:
        rule = intent_parser.parse_intent(request.user_input)
        trigger_engine.save_rule(rule)
        return rule
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/rules", response_model=List[TradeRule])
async def list_rules():
    """
    Phase 3: List all stored Rules
    """
    return trigger_engine.list_rules(active_only=False)

@app.post("/rules/check")
async def check_rules():
    """
    Phase 4: Manually trigger the Engine (Simulate Cron/Webhook)
    """
    executed_logs = trigger_engine.check_and_execute()
    return {"status": "checked", "triggered_count": len(executed_logs), "logs": executed_logs}

@app.post("/analyze/{symbol}", response_model=TradeResponse)
async def analyze_and_trade(symbol: str):
    """
    [Legacy] Trigger the Autonomous Agent (V1)
    """
    try:
        result = bot.run_cycle(symbol)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs")
async def list_reasoning_logs():
    """
    List all reasoning logs (decisions made by the AI).
    """
    log_files = glob.glob(str(bot.log_dir / "*.json"))
    logs = []
    for file_path in log_files:
        try:
            with open(file_path, "r") as f:
                data = json.load(f)
                logs.append({
                    "id": data.get("id"),
                    "timestamp": data.get("timestamp"),
                    "target": data.get("target"),
                    "decision": data.get("final_decision", {}).get("action")
                })
        except Exception:
            continue
            
    # Sort by timestamp descending
    logs.sort(key=lambda x: x["timestamp"], reverse=True)
    return logs

@app.get("/logs/{log_id}")
async def get_reasoning_log(log_id: str):
    """
    Retrieve the full verifiable reasoning chain for a specific decision.
    """
    file_path = bot.log_dir / f"{log_id}.json"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Reasoning log not found")
        
    with open(file_path, "r") as f:
        return json.load(f)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
