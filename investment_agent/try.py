# python3 -m pip install duckduckgo-search
from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.yfinance import YFinanceTools
import os
os.environ["PHI_DATA_API_KEY"] = os.getenv("PHI_DATA_API_KEY", "")

finance_agent = Agent(
    name="Finance Agent",
    model=OpenAIChat(
        id="gpt-3.5-turbo",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, company_info=True, company_news=True)],
    instructions=["Use tables to display data"],
    show_tool_calls=True,
    markdown=True,
)
# finance_agent.print_response("Summarize analyst recommendations for NVDA", stream=True)

from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.yfinance import YFinanceTools

finance_agent = Agent(
    name="Revenue Agent",
    model=OpenAIChat(
        id="gpt-3.5-turbo",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[YFinanceTools(income_statements=True, stock_fundamentals=True)],
    instructions=["Provide a table with revenue figures."],
    show_tool_calls=True,
    markdown=True,
)

# finance_agent.print_response("Show me the latest revenue and TTM revenue for TWO from the income statements for 2024 year", stream=True)

domain_agent = Agent(
    name="Domain Agent",
    model=OpenAIChat(
        id="gpt-3.5-turbo",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[YFinanceTools(company_info=True)],
    instructions=["Just give me the official website for the company"],
    show_tool_calls=True,
    markdown=True,
)

# domain_agent.print_response("What is the official website of TWO?", stream=True)

info_agent = Agent(
    name="Domain Agent",
    model=OpenAIChat(
        id="gpt-3.5-turbo",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[YFinanceTools(company_info=True)],
    instructions=["Give me all the information about the company"],
    show_tool_calls=True,
    markdown=True,
)

# info_agent.print_response("Give me all the information about the company TWO?", stream=True)

from phi.tools.googlesearch import GoogleSearch


agent = Agent(
    name="Search Agent",
    model=OpenAIChat(
        id="gpt-3.5-turbo",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    tools=[GoogleSearch()],
    instructions=["Give flight information for the given destination and source city for the given date using google flights search, give flight info in table format with all the details"],
    show_tool_calls=True,
    markdown=True,
)
agent.print_response("Flight information for Bangalore to Bombay on 27th September 2025", markdown=True)