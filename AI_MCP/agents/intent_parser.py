import json
from agents.crypto_analyst import CryptoAnalyst
from models import TradeRule, Condition, Action

class IntentParser:
    """
    Phase 2: Intent Parsing (AI as Translator)
    Converts Natural Language -> Structured JSON Rule
    """
    def __init__(self):
        # reuse the analyst structure or a new prompt strategy
        self.output_format = """
        {
          "asset": "ethereum",
          "condition": {
            "type": "price_below",
            "value_usd": 2800,
            "asset": "ethereum"
          },
          "action": {
            "type": "buy",
            "amount_usd": 50,
            "asset": "ethereum"
          }
        }
        """

    def parse_intent(self, user_input: str) -> TradeRule:
        print(f"🧠 [IntentParser] Translating: '{user_input}'")
        
        # MOCK LLM PARSING LOGIC
        # In a real system, send `user_input` to Qwen/Llama with system prompt:
        # "Extract trading rule into strict JSON..."
        
        # Simple heuristic parser for the demo to work reliably without a real heavy LLM running
        lower_input = user_input.lower()
        
        # Default fallback
        asset = "ethereum"
        cond_type = "price_below"
        price_target = 3000.0
        action_type = "buy"
        amount = 10.0
        
        # Rudimentary keyword extraction (Mocking the AI)
        if "bitcoin" in lower_input: asset = "bitcoin"
        elif "solana" in lower_input: asset = "solana"
        
        if "above" in lower_input: cond_type = "price_above"
        
        import re
        # Find price
        prices = re.findall(r"\$?(\d+(?:\.\d+)?)", lower_input)
        if len(prices) >= 1:
            # Assuming first number is price target, second is amount
            # This is where the LLM would be smart. We are being dumb but successfully mocking.
            val1 = float(prices[0])
            if val1 > 500: # heuristic: usually price
                price_target = val1
                if len(prices) > 1: amount = float(prices[1])
            else:
                amount = val1
                if len(prices) > 1: price_target = float(prices[1])

        if "sell" in lower_input: action_type = "sell"

        # Construct Object
        rule = TradeRule(
            original_intent=user_input,
            asset=asset,
            condition=Condition(
                type=cond_type,
                asset=asset,
                value_usd=price_target
            ),
            action=Action(
                type=action_type,
                asset=asset,
                amount_usd=amount
            )
        )
        
        print(f"✅ [IntentParser] Generated Rule: {rule.model_dump_json()}")
        return rule
