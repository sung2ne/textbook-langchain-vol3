from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import PromptTemplate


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

# 프롬프트
PROMPT = """Answer the following questions using the available tools. Respond in Korean.

Tools:
{tools}

Format:
Question: the question
Thought: your thinking
Action: tool name from [{tool_names}]
Action Input: input for the tool
Observation: tool result
... (repeat as needed)
Thought: I have the answer
Final Answer: your answer in Korean

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

# 에이전트 생성
llm = OllamaLLM(model="llama4")
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

# 테스트
result = executor.invoke({"input": "'Python'을 뒤집으면?"})
print(result["output"])
