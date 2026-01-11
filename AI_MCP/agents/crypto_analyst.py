from typing import Dict, Any, List
from pydantic import BaseModel, Field
import json

class MarketSignal(BaseModel):
    posture: str = Field(..., description="The recommended action: ACCUMULATE, DISTRIBUTE, or HOLD")
    risk_score: int = Field(..., description="Risk level from 1 (Safe) to 10 (Critical)")
    confidence: float = Field(..., description="Confidence in the analysis from 0.0 to 1.0")
    reasoning: str = Field(..., description="Brief explanation of the analysis based on data")

class CryptoAnalyst:
    """
    The Financial Analysis Component.
    It takes raw market data and produces structured financial signals.
    """
    
    def __init__(self, model_name: str = "qwen2.5:14b"):
        self.model_name = model_name
        # In a real implementation, we would initialize the LLM client here
        # e.g., self.llm = ChatOllama(model=model_name)
    
    def _construct_prompt(self, market_data: Dict[str, Any]) -> str:
        return f"""
        You are a cynical, mathematical crypto trading analyst. 
        You ignore hype and focus purely on risk/reward ratios and market structure.
        
        Analyze the following market data:
        {json.dumps(market_data, indent=2)}
        
        Determine the immediate market posture.
        - ACCUMULATE: Price is in a buy zone with good risk/reward.
        - DISTRIBUTE: Price is overextended, good time to sell.
        - HOLD: Market is choppy or directionless.
        
        Assign a Risk Score (1-10):
        - 1: Extremely low volatility/risk.
        - 10: Extreme volatility or crash imminent.
        
        Respond ONLY with a valid JSON object matching this structure:
        {{
            "posture": "ACCUMULATE" | "DISTRIBUTE" | "HOLD",
            "risk_score": <int 1-10>,
            "confidence": <float 0.0-1.0>,
            "reasoning": "<string explanation>"
        }}
        """

    def analyze(self, market_data: Dict[str, Any]) -> MarketSignal:
        """
        Synthesizes the prompt and (mock) calls the LLM to get a signal.
        """
        # TODO: Replace this mock with actall LLM call via Ollama/LangChain
        # For layout purposes, I'm showing the structure.
        
        print(f"[{self.model_name} ANALYST] Analyzing data for {market_data.get('symbol', 'Unknown')}...")
        prompt = self._construct_prompt(market_data)
        
        # MOCK RESPONSE for now until we wire up the real LLM inference
        # In the real system, you'd do: response = self.llm.invoke(prompt)
        
        # Simulating a response based on price change
        change = market_data.get("change_24h", 0)
        if change < -5:
            return MarketSignal(
                posture="ACCUMULATE", 
                risk_score=4, 
                confidence=0.85, 
                reasoning="Price dropped significantly (-5%), approaching support. RSI likely oversold."
            )
        elif change > 10:
            return MarketSignal(
                posture="DISTRIBUTE", 
                risk_score=8, 
                confidence=0.9, 
                reasoning="Price overheated (+10%). Expect mean reversion."
            )
        else:
             return MarketSignal(
                posture="HOLD", 
                risk_score=5, 
                confidence=0.6, 
                reasoning="Price action is neutral. waiting for confirmation."
            )
