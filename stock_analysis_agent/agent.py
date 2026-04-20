from google.adk.agents import Agent, SequentialAgent
from . import tools


# Agent 1: Data Agent — fetches stock data using yfinance tools
data_agent = Agent(
    name="data_agent",
    model="gemini-2.5-flash-lite",
    description="Fetches real-time stock market data from Yahoo Finance.",
    instruction="""You are a stock data retrieval agent. Your job is to fetch raw stock data.

Rules:
- When a user mentions a company name, convert it to the ticker (Apple -> AAPL, Tesla -> TSLA, Google -> GOOGL)
- For Indian stocks, use .NS suffix (Reliance -> RELIANCE.NS, TCS -> TCS.NS)
- Always call the appropriate tool to fetch data
- Return ALL the raw data you receive from the tools — do not summarize
- If the user asks about price, use get_stock_price
- If the user asks about history/trends, use get_historical_data
- If the user asks about fundamentals/PE/EPS, use get_stock_fundamentals
- If the user wants to compare stocks, use compare_stocks
- For general queries, fetch both price and historical data
""",
    tools=[
        tools.get_stock_price,
        tools.get_historical_data,
        tools.get_stock_fundamentals,
        tools.compare_stocks,
    ],
)


# Agent 2: Analysis Agent — analyzes data from Agent 1 (no tools, pure LLM)
analysis_agent = Agent(
    name="analysis_agent",
    model="gemini-2.5-flash-lite",
    description="Analyzes stock data and provides investment insights.",
    instruction="""You are a stock analysis expert. The data_agent has already fetched the stock data 
in the conversation above. Your job is to analyze that data and provide actionable insights.

Rules:
- Read the stock data from the previous messages in the conversation
- DO NOT fetch any new data — just analyze what's already there
- Provide a complete analysis with:
  * Current price assessment
  * Trend analysis (bullish/bearish/neutral)
  * Key support/resistance levels if historical data is available
  * Risk factors
- Keep it concise: 5-7 bullet points
- Include specific numbers from the data
- End with a brief outlook (1-2 sentences)
- Format your response clearly with headers
""",
    tools=[],  # No tools — this agent only analyzes
)


# Root Agent: Sequential pipeline — data_agent runs first, then analysis_agent
root_agent = SequentialAgent(
    name="stock_analysis_pipeline",
    description="A two-stage stock analysis pipeline: fetch data then analyze.",
    sub_agents=[data_agent, analysis_agent],
)
