from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain_community.tools import DuckDuckGoSearchRun, WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain.tools import tool
from langchain.prompts import PromptTemplate


# 도구들
search = DuckDuckGoSearchRun()
wikipedia = WikipediaQueryRun(
    api_wrapper=WikipediaAPIWrapper(top_k_results=1)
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
PROMPT = """You are a helpful assistant with access to various tools.

Tools available:
{tools}

Always respond in Korean.

Format:
Question: {input}
Thought: (think about which tool to use)
Action: (tool name from [{tool_names}])
Action Input: (input for the tool)
Observation: (result from tool)
... (can repeat)
Thought: I now know the answer
Final Answer: (your answer in Korean)

Begin!
Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

# 에이전트
llm = OllamaLLM(model="llama4")
agent = create_react_agent(llm, tools, prompt)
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
