from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_community.tools import DuckDuckGoSearchRun, WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate


# 도구들
search = DuckDuckGoSearchRun()
wikipedia = WikipediaQueryRun(
    api_wrapper=WikipediaAPIWrapper(lang="ko", top_k_results=1)
)


@tool
def calculator(expression: str) -> str:
    """수학 계산. 예: '2 + 3 * 4'"""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


@tool
def get_date() -> str:
    """현재 날짜를 반환합니다."""
    from datetime import datetime
    return datetime.now().strftime("%Y년 %m월 %d일")


tools = [search, wikipedia, calculator, get_date]

# 프롬프트
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant with access to various tools. Always respond in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 에이전트 (num_predict: 한 번에 생성할 최대 토큰 수, 답이 끝없이 반복되는 것을 막음)
llm = ChatOllama(model="llama3.2", temperature=0, num_predict=512)
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=5,
    handle_parsing_errors=True
)

# 테스트
questions = [
    "오늘이 며칠이야?",
    "알버트 아인슈타인에 대해 알려줘",
    "원주율의 처음 5자리를 곱하면?",
    "2024년 올림픽 개최 도시는?"
]

for q in questions:
    print(f"\n{'='*50}")
    print(f"질문: {q}")
    result = executor.invoke({"input": q})
    print(f"답변: {result['output']}")
