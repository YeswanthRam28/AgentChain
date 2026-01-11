import json
import hashlib
import time
import uuid
from typing import Dict, Any
from pathlib import Path

# In a real MCP setup, these would be MCP Client calls. 
# For this architecture demo, we will simulate the "Network Call" to the local servers.
# We import them to mock the "Remote Procedure Call".
from agents.crypto_analyst import CryptoAnalyst

# MOCKING MCP CLIENT CONNECTIONS
# Real implementation would use: client.call_tool("GlobalMarketData", "get_token_price", { ... })
# We mock the response in MCPClientMock below to avoid needing a running server process for this demo.

class MCPClientMock:
    """
    Simulates sending a request to an MCP server over stdio/http.
    """
    def __init__(self, server_name):
        self.server_name = server_name
        
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        print(f"📡 [MCP Client] Requesting '{tool_name}' from {self.server_name}...")
        
        # MOCK DISPATCHER
        if self.server_name == "market_data":
            if tool_name == "get_token_price":
                # Simulating return from CoinGecko
                return {"price": 3050.50, "change_24h": -5.2, "volatility": "High"}
                
        if self.server_name == "execution":
            if tool_name == "execute_trade":
                reasoning_hash = arguments.get("reasoning_hash")
                return f"✅ SUCCESS: Tx broadcasted with Reasoning Hash: {reasoning_hash}"
            if tool_name == "get_wallet_balance":
                return 5000.0
            if tool_name == "check_liquidity":
                return True
                
        return "Error: Tool not found"

class DecisionMaker:
    def __init__(self):
        self.market_client = MCPClientMock("market_data")
        self.execution_client = MCPClientMock("execution")
        self.analyst = CryptoAnalyst() # internal component
        self.log_dir = Path("data/reasoning_logs")
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
    def run_cycle(self, symbol: str):
        print(f"\n--- 🤖 AgentChain Cycle Start: {symbol} ---")
        
        # 1. GATHER CONTEXT (Eyes)
        # Agent calls MCP Tool to get market data
        market_data = self.market_client.call_tool("get_token_price", {"token_id": symbol})
        print(f"👁️  Data Received: {market_data}")
        
        # 2. ANALYZE (Brain - Analytical Hemisphere)
        # Agent asks the Analyst component for a signal
        signal = self.analyst.analyze(market_data)
        print(f"🧠 Analysis: {signal.posture} (Risk: {signal.risk_score}/10)")
        print(f"   Reasoning: {signal.reasoning}")
        
        # 3. DECIDE (Brain - Executive Hemisphere)
        # Formulate the final intent
        decision_id = str(uuid.uuid4())
        
        if signal.posture == "ACCUMULATE" and signal.risk_score < 7:
            action = "BUY"
            amount = 0.5 # Logic to determine size would be here
        elif signal.posture == "DISTRIBUTE":
            action = "SELL"
            amount = 0.5
        else:
            print("🛑 Decision: HOLD (No action taken)")
            # Create a log even for HOLD decisions for transparency
            reasoning_log = {
                "id": decision_id,
                "timestamp": time.time(),
                "target": symbol,
                "input_data": market_data,
                "analysis": signal.dict(),
                "final_decision": {
                    "action": "HOLD",
                    "reason": "Risk too high or signal neutral"
                }
            }
             # Save Log to Disk
            log_path = self.log_dir / f"{decision_id}.json"
            with open(log_path, "w") as f:
                f.write(json.dumps(reasoning_log, indent=2))
            
            return {
                "status": "HOLD",
                "reasoning_log": reasoning_log,
                "execution_result": None
            }

        # 4. COMMITMENT (The Trust Layer)
        # Create the Reasoning Log
        reasoning_log = {
            "id": decision_id,
            "timestamp": time.time(),
            "target": symbol,
            "input_data": market_data,
            "analysis": signal.dict(),
            "final_decision": {
                "action": action,
                "amount": amount
            }
        }
        
        # Serialize and Hash
        json_str = json.dumps(reasoning_log, sort_keys=True)
        reasoning_hash = hashlib.sha256(json_str.encode()).hexdigest()
        print(f"🔐 Reasoning Reference Created: {reasoning_hash[:12]}...")
        
        # Save Log to Disk (Simulating IPFS upload)
        log_path = self.log_dir / f"{decision_id}.json"
        with open(log_path, "w") as f:
            f.write(json.dumps(reasoning_log, indent=2))
        print(f"💾 Log saved to {log_path}")
        
        # 5. EXECUTE (Hands)
        # Call Execution MCP with the Hash
        result = self.execution_client.call_tool("execute_trade", {
            "action": action,
            "symbol": symbol,
            "amount": amount,
            "reasoning_hash": reasoning_hash,
            "decision_id": decision_id
        })
        
        print(result)
        print("--- Cycle Complete ---\n")
        
        return {
            "status": "EXECUTED",
            "reasoning_log": reasoning_log,
            "execution_result": result,
            "reasoning_hash": reasoning_hash
        }

if __name__ == "__main__":
    bot = DecisionMaker()
    bot.run_cycle("ethereum")
