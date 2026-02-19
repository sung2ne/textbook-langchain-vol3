from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain_ollama import OllamaLLM
from langchain import hub

# LLM
llm = OllamaLLM(model="llama4")

# 도구 정의
def search(query: str) -> str:
    """검색 수행"""
    return f"'{query}'에 대한 검색 결과입니다."

def calculator(expression: str) -> str:
    """수학 계산"""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"

tools = [
    Tool(name="search", func=search, description="정보를 검색합니다"),
    Tool(name="calculator", func=calculator, description="수학 계산을 합니다")
]

# 프롬프트 (LangChain Hub)
prompt = hub.pull("hwchase17/react")

# 에이전트 생성
agent = create_react_agent(llm, tools, prompt)

# 실행기
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,  # 과정 출력
    max_iterations=10
)

# 실행
result = executor.invoke({"input": "100의 제곱근은?"})
print(result["output"])
