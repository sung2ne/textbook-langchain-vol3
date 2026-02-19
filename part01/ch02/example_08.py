from langchain_ollama import OllamaLLM
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import PromptTemplate


# 도구 정의
@tool
def search(query: str) -> str:
    """인터넷에서 정보를 검색합니다."""
    return f"'{query}' 검색 결과: Python은 프로그래밍 언어입니다."


@tool
def calculator(expression: str) -> str:
    """수학 계산을 수행합니다. 예: '2 + 3'"""
    try:
        return str(eval(expression))
    except:
        return "계산 오류"


@tool
def translator(text: str) -> str:
    """영어를 한국어로 번역합니다."""
    # 실제로는 번역 API 사용
    translations = {
        "hello": "안녕하세요",
        "world": "세계",
        "python": "파이썬"
    }
    lower_text = text.lower()
    return translations.get(lower_text, f"'{text}'의 번역")


# 프롬프트
PROMPT = """Answer the following questions as best you can. Use Korean for your final answer.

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
Final Answer: the final answer to the original input question (in Korean)

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT)

# 에이전트 생성
llm = OllamaLLM(model="llama4")
tools = [search, calculator, translator]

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
    "100 나누기 4는?",
    "Python이 뭐야?",
    "Hello를 한국어로 번역해줘"
]

for q in questions:
    print(f"\n질문: {q}")
    result = executor.invoke({"input": q})
    print(f"답변: {result['output']}")
    print("-" * 50)
