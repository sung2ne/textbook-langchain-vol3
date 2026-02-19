from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain_ollama import OllamaLLM
from langchain import hub

# LLM
llm = OllamaLLM(model="llama4")

# 도구
def search(query):
    return f"'{query}'에 대한 검색 결과입니다."

def calculate(expr):
    return str(eval(expr))

tools = [
    Tool(name="search", func=search, description="정보 검색"),
    Tool(name="calculator", func=calculate, description="수학 계산")
]

# 프롬프트
prompt = hub.pull("hwchase17/react")

# 에이전트 생성
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 실행
result = executor.invoke({"input": "100의 제곱근은?"})
print(result["output"])
