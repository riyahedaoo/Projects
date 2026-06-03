import os
from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.yfinance import YFinanceTools
from tickers_list import tickers


query="Which is the current best stock to invest in Indian market?"

main_agent = Agent(
    name="Main Agent",
    model=OpenAIChat(
        id="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[
        # Finance tools for tickers (market, fundamentals, news)
        YFinanceTools(
            stock_price=True,
            analyst_recommendations=True,
            stock_fundamentals=True,
            income_statements=True
        )
    ],
    instructions=[
        "Use the given context to make decisions"
        "Use tables to display data where possible.",
        "All the required data is stored in data folder",
        "Go through all the data folder and summarise it before giving financial advice or suggestion",
        f"Consider only the tickers that are present in created ticker list - {tickers}",
        "Summarize news and macro data in bullet points.",
        "When user asks about books, pull from the vectorstore.",
        "When user asks about tickers, pull from market/news/macro data folders.",
        "Always respond in a clean string format suitable for storage.",
        "When user asks for financial advice use data from data folder to access market/news/macro data for all the tickers"
    ]
)

# retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
# relevant_docs = retriever.get_relevant_documents(query)

# response = main_agent.run(str(relevant_docs)+query)
# print(response.content)
