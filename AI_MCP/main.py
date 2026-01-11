import sys
import os

# Ensure the project root is in python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.decision_maker import DecisionMaker

if __name__ == "__main__":
    print("🚀 Initializing AgentChain System...\n")
    bot = DecisionMaker()
    
    # Run a few cycles for different tokens
    bot.run_cycle("ethereum")
    
    print("\n✅ Demo Complete.")
