from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal, List


class AgentState(TypedDict):
    query: str
    intent: str
    tool_result: str
    final_answer: str


def detect_intent(state: AgentState) -> AgentState:
    """의도 감지"""
    query = state["query"].lower()

    if "계산" in query or "더하기" in query:
        intent = "calculate"
    elif "검색" in query or "찾아" in query:
        intent = "search"
    elif "날씨" in query:
        intent = "weather"
    else:
        intent = "chat"

    return {"intent": intent}


# 아래 네 노드는 라우팅만 보여 주려고 실제 도구 대신 고정 문자열을 돌려주는 자리 표시다.
def use_calculator(state: AgentState) -> AgentState:
    return {"tool_result": "계산 결과: 42"}


def use_search(state: AgentState) -> AgentState:
    return {"tool_result": "검색 결과: 관련 정보를 찾았습니다."}


def use_weather(state: AgentState) -> AgentState:
    return {"tool_result": "날씨: 맑음, 20도"}


def direct_chat(state: AgentState) -> AgentState:
    return {"tool_result": "일반 대화 응답"}


def generate_answer(state: AgentState) -> AgentState:
    return {"final_answer": f"질문: {state['query']}\n결과: {state['tool_result']}"}


def route_by_intent(state: AgentState) -> Literal["calc", "search", "weather", "chat"]:
    intent_map = {
        "calculate": "calc",
        "search": "search",
        "weather": "weather",
        "chat": "chat"
    }
    return intent_map.get(state["intent"], "chat")


graph = StateGraph(AgentState)

graph.add_node("detect", detect_intent)
graph.add_node("calc", use_calculator)
graph.add_node("search", use_search)
graph.add_node("weather", use_weather)
graph.add_node("chat", direct_chat)
graph.add_node("answer", generate_answer)

graph.set_entry_point("detect")

graph.add_conditional_edges(
    "detect",
    route_by_intent,
    {
        "calc": "calc",
        "search": "search",
        "weather": "weather",
        "chat": "chat"
    }
)

for node in ["calc", "search", "weather", "chat"]:
    graph.add_edge(node, "answer")

graph.add_edge("answer", END)

app = graph.compile()

# 테스트
queries = [
    "100 더하기 200 계산해줘",
    "파이썬 튜토리얼 검색해줘",
    "오늘 날씨 어때?",
    "안녕하세요!"
]

for q in queries:
    result = app.invoke({
        "query": q, "intent": "", "tool_result": "", "final_answer": ""
    })
    print(f"Q: {q}")
    print(f"A: {result['final_answer']}")
    print("-" * 40)
