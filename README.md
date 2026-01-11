# AgentChain

An autonomous crypto trading agent with **Proof-of-Reasoning** and **MCP Architecture**.

## Architecture
See [ARCHITECTURE.md](./ARCHITECTURE.md) for the detailed design.

## Components
1. **Decision Maker**: The main orchestrator (`agents/decision_maker.py`).
2. **Crypto Analyst**: Financial reasoning engine (`agents/crypto_analyst.py`).
3. **MCP Servers**:
   - `market_data/`: Fetches crypto prices.
   - `execution/`: Simulates on-chain trades with reasoning verification.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the API Server**:
   ```bash
   python api_server.py
   ```

## Local LLM
This project is designed to work with **Ollama**.
Recommended Model: `qwen2.5:14b`
```bash
ollama run qwen2.5:14b
```
