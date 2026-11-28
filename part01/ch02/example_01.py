from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import Tool
from langchain_core.prompts import ChatPromptTemplate

# 1. LLM 준비 (도구 호출을 지원하는 챗 모델)
llm = ChatOllama(model="llama3.2", temperature=0)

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
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the tools when needed. Answer in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 4. 에이전트 생성
agent = create_tool_calling_agent(llm, tools, prompt)

# 5. 실행기
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)

# 6. 실행
result = executor.invoke({"input": "철수에게 인사해줘"})
print(result["output"])


from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import Tool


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

# 에이전트 생성 (prompt는 위와 동일)
llm = ChatOllama(model="llama3.2", temperature=0)

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 복합 질문
result = executor.invoke({
    "input": "'Hello World'의 글자 수에 10을 곱하면?"
})
print(result["output"])


from langchain_core.tools import tool
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor


@tool
def search_web(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    # 실제로는 검색 API 호출
    return f"'{query}'에 대한 검색 결과입니다."


@tool
def get_current_time() -> str:
    """현재 시간을 반환합니다."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool
def calculate(expression: str) -> str:
    """수학 표현식을 계산합니다. 예: '2 + 3 * 4'"""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"계산 오류: {e}"


# 도구 목록
tools = [search_web, get_current_time, calculate]

# 에이전트 생성
agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 실행
result = executor.invoke({"input": "현재 시간이 몇 시야?"})


# 나쁜 예 (tool은 위 블록에서 import)
@tool
def func1(x: str) -> str:
    """함수1"""  # 설명이 없어 언제 쓸지 모름
    return x

# 좋은 예
@tool
def calculate_tax(income: str) -> str:
    """
    연소득을 입력받아 예상 세금을 계산합니다.
    입력: 연소득 (원 단위, 숫자만)
    출력: 예상 세금 (원)
    예: '50000000' -> '5000000'
    """
    income_val = float(income)
    tax = income_val * 0.1  # 단순화
    return str(int(tax))


executor = AgentExecutor(
    agent=agent,
    tools=tools,

    # 출력 옵션
    verbose=True,           # 과정 출력
    return_intermediate_steps=True,  # 중간 단계 반환

    # 실행 제어
    max_iterations=10,      # 최대 반복 횟수
    max_execution_time=60,  # 최대 실행 시간 (초)
    early_stopping_method="force",  # 조기 종료 방식 (이 에이전트는 "force"만 지원)

    # 오류 처리
    handle_parsing_errors=True,  # 파싱 오류 처리
)

# 중간 단계 확인
result = executor.invoke({"input": "10 + 20을 계산해줘"})

print("최종 답변:", result["output"])
print("중간 단계:", result.get("intermediate_steps", []))


executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True  # 파싱 오류 자동 처리
)

# 또는 커스텀 오류 처리
def handle_error(error):
    return f"오류 발생: {error}. 다시 시도하세요."

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    handle_parsing_errors=handle_error
)


from langchain_core.callbacks import BaseCallbackHandler
from langchain_classic.agents import AgentExecutor


class AgentMonitor(BaseCallbackHandler):
    """에이전트 모니터링"""

    def on_agent_action(self, action, **kwargs):
        print(f"🔧 도구 사용: {action.tool}")
        print(f"   입력: {action.tool_input}")

    def on_agent_finish(self, finish, **kwargs):
        print(f"✅ 완료: {finish.return_values}")

    def on_tool_start(self, serialized, input_str, **kwargs):
        print(f"⚙️ 도구 시작: {serialized['name']}")

    def on_tool_end(self, output, **kwargs):
        print(f"📤 도구 결과: {output[:100]}...")


# 콜백 적용 (invoke의 config로 넘김)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=False  # 기본 출력 끄기
)

result = executor.invoke(
    {"input": "현재 시간 알려줘"},
    config={"callbacks": [AgentMonitor()]}
)


from langchain_ollama import ChatOllama
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate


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


# 프롬프트 (최종 답은 한국어로)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the tools when needed. Answer in Korean."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 에이전트 생성
llm = ChatOllama(model="llama3.2", temperature=0)
tools = [search, calculator, translator]

agent = create_tool_calling_agent(llm, tools, prompt)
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
