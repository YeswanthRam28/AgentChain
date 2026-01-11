# AgentChain: Autonomous, Transparent, On-Chain Trading Agent
## Architecture Design Document

### 1. System Overview
AgentChain is a system where an AI agent trades crypto assets autonomously. Unlike standard bots, AgentChain provides **Proof-of-Reasoning**: every trade is accompanied by a cryptographic commitment to the logic, data, and decisions that led to it.

The system utilizes the **Model Context Protocol (MCP)** to modularize access to data and execution, ensuring the "Brain" (AI) is decoupled from the "Hands" (Wallet) and "Eyes" (Market Data).

### 2. Core Components

#### A. The Primary Decision Agent (The Orchestrator)
*   **Role**: The central brain. It maintains the "Identity" of the trader.
*   **Responsibility**:
    *   Receives high-level goals (e.g., "Accumulate ETH without exceeding 2% risk").
    *   Queries MCP servers for data.
    *   Synthesizes input from the Analysis Component.
    *   Constructs a **Reasoning Trace**.
    *   Signifies the final intent to trade.
*   **Technology**: Python-based LangGraph or formatting-constrained LLM loop.

#### B. The Financial Analysis Component (The Analyst)
*   **Role**: A specialized subgraph or distinct model prompting strategy.
*   **Responsibility**:
    *   Doesn't care about the blockchain or wallet.
    *   Focuses purely on math and signals (RSI, Moving Averages, Volatility).
    *   Can be implemented as an MCP Server that exposes tools like `get_technical_analysis(symbol)` or `run_risk_simulation(portfolio)`.

#### C. MCP Servers (The Peripherals)
We route all external interactions through MCP to allow hot-swapping tools without changing the core agent code.

1.  **Context Server: Market Data**
    *   **Tools**: `get_current_price`, `get_historical_candles`, `get_token_metadata`.
    *   **Source**: CoinGecko API, Binance API, or RPC calls.
2.  **Context Server: On-Chain Execution**
    *   **Reasoning**: This is the "Dangerous" server. It holds the private key (or access to a signer).
    *   **Tools**: `estimate_gas`, `verify_allowance`, `execute_swap_uniswap`.
    *   **Safety**: This server requires the "Reasoning Hash" (see Sec 3) to be passed as an argument to any trade function.

### 3. Workflow & Transparency (The Trust Layer)
To achieve "transparent and verifiable" decisions, we implement a **Reasoning Log Lifecycle**:

1.  **Input Phase**: Agent queries Market Data MCP. (Inputs are logged: Price=$3000, Volatility=High).
2.  **Analysis Phase**: Agent asks Analyst for opinion. (Output: "Bearish divergence detected").
3.  **Deliberation Phase**: Primary Agent generates a JSON structure:
    ```json
    {
      "timestamp": 1715420000,
      "inputs": { "eth_price": 3000 },
      "reasoning": "Price rejection at resistance + Bearish divergence.",
      "decision": "SELL",
      "action": { "dex": "Uniswap", "amount": 1.5, "min_out": 4400 }
    }
    ```
4.  **Commitment Phase (The Hook)**:
    *   The Agent calculates `SHA256(Reasoning_JSON)`.
    *   The Agent calls the **Execution MCP**: `execute_swap(..., reasoning_hash="0xabc...")`.
5.  **Execution Phase**:
    *   The Smart Contract Transaction includes the `reasoning_hash` as calldata or an event log.
    *   The full `Reasoning_JSON` is uploaded to IPFS/Arweave.
6.  **Verification Phase**:
    *   Anyone seeing the TX on-chain can read the Hash.
    *   They fetch the JSON from IPFS.
    *   They verify `Hash(JSON) == OnChainHash`.
    *   They read the JSON to see *why* the bot sold.

### 4. Implementation Plan

#### Technology Stack
*   **Language**: Python 3.10+
*   **Protocol**: `mcp` (Model Context Protocol python SDK)
*   **Framework**: `langchain` or `langgraph` for flow control.
*   **Blockchain**: `web3.py` for EVM interaction.
*   **Local LLM**: Ollama.

#### Folder Structure
```
AgentChain/
├── agents/
│   ├── decision_maker.py  # The primary loop
│   └── crypto_analyst.py  # Specialized prompts/logic
├── mcp_servers/
│   ├── market_data/       # Fetches prices
│   └── execution/         # Handles wallets/signing
├── data/
│   └── reasoning_logs/    # Local storage of decision JSONs
└── main.py                # Entry point
```

### 5. Local LLM Recommendation
For this task, the model needs to be **exceptionally good at JSON formatting** and **tool calling**.

**Recommendation: `qwen2.5:14b`**
*   **Why**: It outperforms Llama 3 in coding and structured output benchmarks. It is strict with following formats (essential for MCP).
*   **Alternative**: `llama3.1:8b` (Faster, very good generalist).

To run it:
```bash
ollama run qwen2.5:14b
```
