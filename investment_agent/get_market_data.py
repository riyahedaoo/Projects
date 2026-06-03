from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.yfinance import YFinanceTools
from tickers_list import tickers
import os
os.environ["PHI_DATA_API_KEY"] = os.getenv("PHI_DATA_API_KEY", "")

finance_agent = Agent(
    name="Finance Agent",
    model=OpenAIChat(
        id="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, stock_fundamentals=True, income_statements=True)],
    instructions=["Use tables to display data", "Respond in a string storable format"]
)

for i in range(1,25):
    print(i)
    ticker = tickers[i]
    prompt = f"Get me the latest market data for {ticker}, summarize the analyst recommendations, and provide a summary of stock fundamentals and recent income statements in a detailed format."

    response = finance_agent.run(prompt)
    result = str(response.content)
    with open(f"market_data/{ticker}.txt", "w", encoding="utf-8") as file:
        file.write(result)