from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain.prompts import PromptTemplate

# 1. LLM 준비
llm = OllamaLLM(model="llama4")

# 2. 도구 정의
def greet(name: str) -> str:
    """이름으로 인사합니다."""
    return f"안녕하세요, {name}님!"

tools = [
    Tool(
        name="greet",
        func=greet,
        description="이름을 받아 인사말을 생성합니다. 입력: 이름"
    )
]

# 3. 프롬프트
PROMPT = """Answer the following questions as best you can.

You have access to the following tools:
{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

# 4. 에이전트 생성
agent = create_react_agent(llm, tools, prompt)

# 5. 실행기
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)

# 6. 실행
result = executor.invoke({"input": "철수에게 인사해줘"})
print(result["output"])
