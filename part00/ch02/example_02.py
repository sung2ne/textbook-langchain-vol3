from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import Tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

# LLM (도구 호출을 지원하는 챗 모델)
llm = ChatOllama(model="llama3.2", temperature=0)

# 도구
def search(query):
    return f"'{query}'에 대한 검색 결과입니다."

def calculate(expr):
    try:
        return str(eval(expr))
    except Exception as e:
        return f"계산 오류: {e}"

tools = [
    Tool(name="search", func=search, description="정보 검색"),
    Tool(name="calculator", func=calculate, description="수학 계산. 입력: 파이썬 수식 (예: 100 ** 0.5)")
]

# 프롬프트
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the tools when needed. Answer in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 에이전트 생성
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 실행
result = executor.invoke({"input": "100의 제곱근은?"})
print(result["output"])
