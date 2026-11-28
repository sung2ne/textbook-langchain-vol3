from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate


# 1. 도구 정의
@tool
def calculate(expression: str) -> str:
    """수학 계산을 수행합니다."""
    try:
        # 예제용: 내장 함수를 막고 식만 계산한다. 실제 서비스에서는 eval을 쓰지 않는다
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception:
        return "계산 오류"


@tool
def search(query: str) -> str:
    """정보를 검색합니다."""
    return f"'{query}'에 대한 검색 결과입니다."


# 2. 에이전트 생성 (도구 호출을 지원하는 챗 모델, PART 01 Ch 02와 같은 방식)
llm = ChatOllama(model="llama3.2", temperature=0)
tools = [calculate, search]
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the available tools when needed. Respond in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)

# 3. 에이전트 실행기
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=10
)

# 4. 실행
# result = executor.invoke({"input": "2 + 2는 얼마인가요?"})
