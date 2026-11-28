from langgraph.graph import StateGraph, END
from langchain_ollama import OllamaLLM
from langchain_core.tools import tool
from typing import TypedDict, List, Annotated, Literal
from operator import add
import re


# 상태
class CompleteAgentState(TypedDict):
    input: str
    chat_history: Annotated[List[dict], add]
    agent_outcome: str
    intermediate_steps: Annotated[List[tuple], add]
    iteration: int
    max_iterations: int
    final_answer: str


# 도구
@tool
def web_search(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    return f"'{query}' 검색 결과: 관련 정보를 찾았습니다."


@tool
def math_calc(expression: str) -> str:
    """수학 계산을 수행합니다. 예: '2 + 3 * 4'"""
    try:
        return str(eval(expression))
    except Exception as e:
        return f"계산 오류: {e}"


@tool
def get_time() -> str:
    """현재 시간을 반환합니다."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOLS = [web_search, math_calc, get_time]
TOOL_MAP = {t.name: t for t in TOOLS}

llm = OllamaLLM(model="llama3.2", stop=["\nObservation"])


def build_prompt(state: CompleteAgentState) -> str:
    """프롬프트 구성"""
    tool_desc = "\n".join([f"- {t.name}: {t.description}" for t in TOOLS])

    history = ""
    for msg in state.get("chat_history", [])[-3:]:
        history += f"{msg['role']}: {msg['content']}\n"

    scratchpad = ""
    for action, obs in state.get("intermediate_steps", []):
        scratchpad += f"Action: {action['tool']}\nAction Input: {action['input']}\nObservation: {obs}\nThought: "

    return f"""You are a helpful assistant. Answer in Korean.

History:
{history}

Tools:
{tool_desc}

Format:
Thought: thinking
Action: tool name
Action Input: input
Observation: result
...
Final Answer: Korean answer

Question: {state['input']}
Thought: {scratchpad}"""


def agent(state: CompleteAgentState) -> CompleteAgentState:
    """에이전트 추론"""
    prompt = build_prompt(state)
    response = llm.invoke(prompt)
    return {
        "agent_outcome": response,
        "iteration": state["iteration"] + 1
    }


def tools(state: CompleteAgentState) -> CompleteAgentState:
    """도구 실행"""
    outcome = state["agent_outcome"]

    action_match = re.search(r'Action:\s*(\w+)', outcome)
    input_match = re.search(r'Action Input:\s*(.+?)(?:\n|$)', outcome)

    if action_match and input_match:
        tool_name = action_match.group(1)
        tool_input = input_match.group(1).strip()

        if tool_name in TOOL_MAP:
            result = TOOL_MAP[tool_name].run(tool_input)
            return {
                "intermediate_steps": [({"tool": tool_name, "input": tool_input}, result)]
            }

    return {"intermediate_steps": []}


def extract(state: CompleteAgentState) -> CompleteAgentState:
    """답변 추출"""
    outcome = state["agent_outcome"]
    # 표지는 대소문자를 가리지 않고 찾는다(final answer:처럼 소문자로 쓰기도 한다)
    parts = re.split(r"final answer:", outcome, flags=re.IGNORECASE)
    if len(parts) > 1:
        answer = parts[-1].strip()
    elif re.search(r"action\s*:", outcome, flags=re.IGNORECASE):
        # 도구를 부르려던 채로 끝났다(반복 한도 등)
        answer = "답변을 생성할 수 없습니다."
    else:
        # 표지 없이 답만 쓴 경우는 그 글을 답으로 쓴다
        answer = outcome.strip()
    return {"final_answer": answer}


def save_history(state: CompleteAgentState) -> CompleteAgentState:
    """기록 저장"""
    return {
        "chat_history": [
            {"role": "user", "content": state["input"]},
            {"role": "assistant", "content": state["final_answer"]}
        ]
    }


def router(state: CompleteAgentState) -> Literal["tools", "extract"]:
    """라우팅"""
    if state["iteration"] >= state["max_iterations"]:
        return "extract"

    outcome = state["agent_outcome"]

    if "Final Answer:" in outcome:
        return "extract"

    if "Action:" in outcome:
        return "tools"

    return "extract"


# 그래프 구성
graph = StateGraph(CompleteAgentState)

graph.add_node("agent", agent)
graph.add_node("tools", tools)
graph.add_node("extract", extract)
graph.add_node("save", save_history)

graph.set_entry_point("agent")

graph.add_conditional_edges("agent", router, {
    "tools": "tools",
    "extract": "extract"
})

graph.add_edge("tools", "agent")
graph.add_edge("extract", "save")
graph.add_edge("save", END)

app = graph.compile()


# 실행
def chat(message: str, history: list = None):
    """대화 함수"""
    result = app.invoke({
        "input": message,
        "chat_history": history or [],
        "agent_outcome": "",
        "intermediate_steps": [],
        "iteration": 0,
        "max_iterations": 5,
        "final_answer": ""
    })
    return result["final_answer"], result["chat_history"]


# 테스트
history = []
questions = [
    "현재 시간이 몇 시야?",
    "100 곱하기 25 계산해줘",
    "파이썬 튜토리얼 검색해줘"
]

for q in questions:
    answer, history = chat(q, history)
    print(f"Q: {q}")
    print(f"A: {answer}")
    print("=" * 50)
