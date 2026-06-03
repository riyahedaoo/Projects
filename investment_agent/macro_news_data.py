import os
from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.yfinance import YFinanceTools
from tickers_list import tickers

# 1. Finance News Agent
news_agent = Agent(
    name="Finance News Agent",
    model=OpenAIChat(
        id="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[
        YFinanceTools(
            company_news=True  # Enables fetching of company news
        )
    ],
    instructions=[
        "Use tables to display data",
        "Respond in a string storable format"
    ]
)

macro_agent = Agent(
    name="Macro Data Agent",
    model=OpenAIChat(
        id="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[
        YFinanceTools(
            stock_price=True,
            stock_fundamentals=True,
            income_statements=True,
            analyst_recommendations=False  # not needed for macro
        )
    ],
    instructions=[
        "Fetch macro data using proxy tickers (e.g., ^NSEI for Nifty 50, ^BSESN for Sensex, ^IRX for US Treasury rates)",
        "Use tables to display data",
        "Respond in a string storable format"
    ]
)


for i in range(0,25):
    print(i)
    ticker = tickers[i]
    prompt = f"Get me the latest stock update news and market data for {ticker}, summarize the results."

    response = news_agent.run(prompt)
    result = str(response.content)
    with open(f"data/news_data/{ticker}.txt", "w", encoding="utf-8") as file:
        file.write(result)

    prompt = f"Get me the latest macro update data for {ticker}, summarize the results."

    response = macro_agent.run(prompt)
    result = str(response.content)
    with open(f"data/macro_data/{ticker}.txt", "w", encoding="utf-8") as file:
        file.write(result)

