from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain.prompts import PromptTemplate


# 도구들
def add(a_b: str) -> str:
    """두 숫자를 더합니다. 입력 형식: '숫자1, 숫자2'"""
    try:
        a, b = map(float, a_b.split(","))
        return str(a + b)
    except:
        return "올바른 형식: '숫자1, 숫자2'"


def multiply(a_b: str) -> str:
    """두 숫자를 곱합니다. 입력 형식: '숫자1, 숫자2'"""
    try:
        a, b = map(float, a_b.split(","))
        return str(a * b)
    except:
        return "올바른 형식: '숫자1, 숫자2'"


def get_length(text: str) -> str:
    """텍스트의 길이를 반환합니다."""
    return str(len(text))


tools = [
    Tool(name="add", func=add, description="두 숫자 덧셈. 입력: '숫자1, 숫자2'"),
    Tool(name="multiply", func=multiply, description="두 숫자 곱셈. 입력: '숫자1, 숫자2'"),
    Tool(name="length", func=get_length, description="텍스트 길이 계산. 입력: 텍스트")
]

# 에이전트 생성
llm = OllamaLLM(model="llama4")
prompt = PromptTemplate.from_template(PROMPT)  # 위와 동일

agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 복합 질문
result = executor.invoke({
    "input": "'Hello World'의 글자 수에 10을 곱하면?"
})
print(result["output"])
