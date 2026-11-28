import os
import requests
from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate


@tool
def get_exchange_rate(currency: str) -> str:
    """
    환율을 조회합니다.

    Args:
        currency: 통화 코드 (USD, EUR, JPY 등)
    """
    # 무료 환율 API
    url = f"https://open.er-api.com/v6/latest/{currency}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        if data.get("result") != "success":
            return "환율 정보를 가져올 수 없습니다."

        rates = data.get("rates", {})
        krw = rates.get("KRW", 0)

        return f"1 {currency} = {krw:,.2f} KRW"

    except Exception as e:
        return f"환율 조회 오류: {e}"


@tool
def get_crypto_price(symbol: str) -> str:
    """
    암호화폐 가격을 조회합니다.

    Args:
        symbol: 암호화폐 심볼 (bitcoin, ethereum 등)
    """
    url = f"https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": symbol.lower(),
        "vs_currencies": "usd,krw"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        if symbol.lower() not in data:
            return f"'{symbol}'을 찾을 수 없습니다."

        prices = data[symbol.lower()]
        usd = prices.get("usd", 0)
        krw = prices.get("krw", 0)

        return f"{symbol}: ${usd:,.2f} USD / {krw:,.0f} KRW"

    except Exception as e:
        return f"가격 조회 오류: {e}"


# 에이전트 설정
tools = [get_exchange_rate, get_crypto_price]

# Ch 01 「에이전트에 도구 연결」과 같은 도구 호출 에이전트
prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer the following questions using the available tools. Respond in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

llm = ChatOllama(model="llama3.2", temperature=0)
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

# 테스트
questions = [
    "현재 달러 환율이 얼마야?",
    "비트코인 가격은?"
]

for q in questions:
    print(f"\n질문: {q}")
    result = executor.invoke({"input": q})
    print(f"답변: {result['output']}")
