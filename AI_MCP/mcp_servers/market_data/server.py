from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

# Initialize the FastMCP server
mcp = FastMCP("CryptoMarketData")

BASE_URL = "https://api.coingecko.com/api/v3"

@mcp.tool()
async def get_token_price(token_id: str, currency: str = "usd") -> str:
    """
    Fetch the current price of a crypto token.
    
    Args:
        token_id: The API ID of the token (e.g., 'bitcoin', 'ethereum', 'solana').
        currency: The target currency to get price in (default: 'usd').
    """
    url = f"{BASE_URL}/simple/price"
    params = {
        "ids": token_id,
        "vs_currencies": currency,
        "include_24hr_change": "true",
        "include_last_updated_at": "true"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if token_id not in data:
                return f"Error: Token '{token_id}' not found."
                
            price = data[token_id][currency]
            change = data[token_id].get(f"{currency}_24h_change", 0)
            
            return f"Current price of {token_id}: {price} {currency.upper()} (24h Change: {change:.2f}%)"
        except httpx.HTTPError as e:
            return f"Error fetching price: {str(e)}"

@mcp.tool()
async def get_trending_tokens() -> str:
    """
    Get the top 7 trending search coins on CoinGecko.
    """
    url = f"{BASE_URL}/search/trending"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            
            coins = data.get("coins", [])
            if not coins:
                return "No trending data available."
            
            result = "Top Trending Tokens:\n"
            for item in coins:
                coin = item["item"]
                result += f"- {coin['name']} ({coin['symbol']}) - Rank #{coin['market_cap_rank']}\n"
                
            return result
        except httpx.HTTPError as e:
            return f"Error fetching trending: {str(e)}"

@mcp.tool()
async def get_token_market_data(token_id: str) -> str:
    """
    Get detailed market data including market cap, volume, and high/low 24h.
    
    Args:
        token_id: The API ID of the token (e.g., 'bitcoin').
    """
    url = f"{BASE_URL}/coins/{token_id}"
    params = {
        "localization": "false",
        "tickers": "false",
        "market_data": "true",
        "community_data": "false",
        "developer_data": "false",
        "sparkline": "false"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            market_data = data.get("market_data", {})
            name = data.get("name", token_id)
            symbol = data.get("symbol", "").upper()
            
            current_price = market_data.get("current_price", {}).get("usd", "N/A")
            market_cap = market_data.get("market_cap", {}).get("usd", "N/A")
            total_volume = market_data.get("total_volume", {}).get("usd", "N/A")
            high_24h = market_data.get("high_24h", {}).get("usd", "N/A")
            low_24h = market_data.get("low_24h", {}).get("usd", "N/A")
            
            summary = (
                f"Market Data for {name} ({symbol}):\n"
                f"Price: ${current_price}\n"
                f"Market Cap: ${market_cap}\n"
                f"24h Volume: ${total_volume}\n"
                f"24h High: ${high_24h}\n"
                f"24h Low: ${low_24h}"
            )
            return summary
        except httpx.HTTPError as e:
            return f"Error fetching market data: {str(e)}"

if __name__ == "__main__":
    # This runs the server over stdio
    mcp.run()
