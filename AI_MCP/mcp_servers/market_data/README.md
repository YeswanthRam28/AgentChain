# Market Data MCP Server

This MCP server provides cryptocurrency market data using the CoinGecko API.

## Tools
- `get_token_price(token_id, currency)`: Get current price and 24h change.
- `get_trending_tokens()`: List top 7 trending coins.
- `get_token_market_data(token_id)`: Get detailed stats (Market Cap, Volume, High/Low).

## Usage
To run this server manually (for testing):
```bash
python mcp_servers/market_data/server.py
```
It communicates via Stdio, so it is meant to be connected to an MCP client/host.
