from langchain_openai import ChatOpenAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain import hub


# 1. 도구 정의
@tool
def calculate(expression: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


@tool
def search(query: str) -> str:
    """정보를 검색합니다."""
    return f"'{query}'에 대한 검색 결과입니다."


# 2. 에이전트 생성
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
tools = [calculate, search]
prompt = hub.pull("hwchase17/react")

agent = create_react_agent(llm, tools, prompt)

# 3. 에이전트 실행기
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=10
)

# 4. 실행
# result = executor.invoke({"input": "2 + 2는 얼마인가요?"})
