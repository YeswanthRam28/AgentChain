from typing import Literal, Optional, Union
from pydantic import BaseModel, Field
import uuid
import time

class Condition(BaseModel):
    type: Literal["price_below", "price_above"]
    asset: str
    value_usd: float

class Action(BaseModel):
    type: Literal["buy", "sell"]
    asset: str
    amount_usd: float

class TradeRule(BaseModel):
    rule_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    original_intent: str
    asset: str
    condition: Condition
    action: Action
    status: Literal["active", "triggered", "disabled"] = "active"
    created_at: float = Field(default_factory=time.time)
    armed_at: float = Field(default_factory=lambda: time.time() + 10) # Arm after 10 seconds
    execution_mode: Literal["once", "recurring"] = "once"

class RuleExecutionLog(BaseModel):
    log_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    rule_id: str
    trigger_event: str
    observed_price: float
    action_taken: str
    reasoning_hash: str
    timestamp: float = Field(default_factory=time.time)
