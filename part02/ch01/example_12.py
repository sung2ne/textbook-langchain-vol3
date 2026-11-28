from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate


@tool
def get_time() -> str:
    """현재 시간을 반환합니다."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool
def calculate(expression: str) -> str:
    """수학 계산을 수행합니다. 예: '2 + 3 * 4'"""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


@tool
def reverse_text(text: str) -> str:
    """텍스트를 뒤집습니다."""
    return text[::-1]


tools = [get_time, calculate, reverse_text]

# 프롬프트: 도구 목록은 모델에 따로 전달되고,
# agent_scratchpad 자리에 도구 호출과 그 결과 메시지가 쌓인다
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the available tools when needed. Respond in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 에이전트 생성 (도구 호출을 지원하는 챗 모델)
llm = ChatOllama(model="llama3.2", temperature=0)
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

# 테스트
result = executor.invoke({"input": "'Python'을 뒤집으면?"})
print(result["output"])
