import json
import hashlib
import time
from pathlib import Path
from typing import List, Optional

from models import TradeRule, RuleExecutionLog
from agents.decision_maker import MCPClientMock

class TriggerEngine:
    """
    Phase 4: Trigger Engine
    Deterministic Execution Loop: Checks Rules -> Triggers Actions
    """
    def __init__(self):
        self.rules_dir = Path("data/rules")
        self.rules_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir = Path("data/execution_logs")
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.market_client = MCPClientMock("market_data")
        self.execution_client = MCPClientMock("execution")

    def save_rule(self, rule: TradeRule):
        path = self.rules_dir / f"{rule.rule_id}.json"
        with open(path, "w") as f:
            f.write(rule.model_dump_json(indent=2))
        print(f"📝 Rule Stored: {rule.rule_id}")

    def list_rules(self, active_only=True) -> List[TradeRule]:
        rules = []
        for f in self.rules_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text())
                rule = TradeRule(**data)
                if active_only and rule.status != "active":
                    continue
                rules.append(rule)
            except Exception:
                continue
        return rules

    def get_rule(self, rule_id: str) -> Optional[TradeRule]:
        path = self.rules_dir / f"{rule_id}.json"
        if not path.exists(): return None
        return TradeRule(**json.loads(path.read_text()))

    def check_and_execute(self):
        """
        The 'Cron' Job. Iterates all active rules.
        """
        print("\n⚙️  [TriggerEngine] Checking active rules...")
        active_rules = self.list_rules()
        results = []

        if not active_rules:
            print("   No active rules found.")
            return []

        # 1. Fetch Market Data (Optimization: Batch fetch in real world)
        # For now, simplistic loop
        for rule in active_rules:
            # Check 1: Armed Delay
            if time.time() < rule.armed_at:
                print(f"   ⏳ Rule {rule.rule_id} arming in {int(rule.armed_at - time.time())}s...")
                continue

            print(f"   🔎 Checking Rule {rule.rule_id} ({rule.asset})...")
            
            # Phase 4.1: Check Condition
            market_data = self.market_client.call_tool("get_token_price", {"token_id": rule.asset})
            current_price = market_data.get("price", 0)
            
            triggered = False
            trigger_reason = ""
            
            if rule.condition.type == "price_below":
                if current_price < rule.condition.value_usd:
                    triggered = True
                    trigger_reason = f"Price ${current_price} < Limit ${rule.condition.value_usd}"
            elif rule.condition.type == "price_above":
                if current_price > rule.condition.value_usd:
                    triggered = True
                    trigger_reason = f"Price ${current_price} > Limit ${rule.condition.value_usd}"

            if triggered:
                print(f"   ⚡ TRIGGERED: {trigger_reason}")
                
                # Phase 5: Safety Checks (Gated Execution)
                print("   🛡️ Performing Safety MCP Checks...")
                balance = self.execution_client.call_tool("get_wallet_balance", {"token_address": "USDT"})
                liquidity = self.execution_client.call_tool("check_liquidity", {"token_address": rule.asset, "amount": rule.action.amount_usd})
                
                if balance < rule.action.amount_usd:
                    print(f"   ❌ Safety Check Failed: Insufficient Balance (${balance} < ${rule.action.amount_usd})")
                    continue
                    
                if not liquidity:
                    print(f"   ❌ Safety Check Failed: Insufficient Liquidity")
                    continue
                    
                print("   ✅ Safety Checks Passed (Balance & Liquidity OK)")

                # Phase 7: Reasoning & Proof
                proof_data = {
                    "rule_id": rule.rule_id,
                    "condition": rule.condition.dict(),
                    "observed_price": current_price,
                    "timestamp": time.time(),
                    "trigger_reason": trigger_reason,
                    "safety_checks": {"balance_check": "PASS", "liquidity_check": "PASS"}
                }
                proof_json = json.dumps(proof_data, sort_keys=True)
                reasoning_hash = hashlib.sha256(proof_json.encode()).hexdigest()
                
                # Phase 6: Execution
                exec_result = self.execution_client.call_tool("execute_trade", {
                    "action": rule.action.type.upper(),
                    "symbol": rule.asset,
                    "amount": rule.action.amount_usd, 
                    "reasoning_hash": reasoning_hash,
                    "decision_id": f"exec_{rule.rule_id}_{int(time.time())}"
                })
                
                # Log it
                log = RuleExecutionLog(
                    rule_id=rule.rule_id,
                    trigger_event=trigger_reason,
                    observed_price=current_price,
                    action_taken=f"{rule.action.type} ${rule.action.amount_usd}",
                    reasoning_hash=reasoning_hash
                )
                self._save_log(log)
                
                # Update Rule Status -> prevent re-execution if applicable
                if rule.execution_mode == "once":
                    rule.status = "triggered"
                    self.save_rule(rule)
                    print(f"   🛑 Rule {rule.rule_id} marked as TRIGGERED (One-time execution)")
                
                results.append(log)
            else:
                print(f"   💤 No trigger. {rule.condition.type} {rule.condition.value_usd} (Current: {current_price})")

        return results

    def _save_log(self, log: RuleExecutionLog):
        path = self.logs_dir / f"{log.log_id}.json"
        path.write_text(log.model_dump_json(indent=2))
        print(f"   💾 Execution Proof Saved: {log.log_id}")
