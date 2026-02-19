from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional


class State(TypedDict):
    query: str
    result: Optional[str]
    feedback: Optional[str]


def search(state: State) -> dict:
    """검색 수행"""
    return {"result": f"'{state['query']}' 검색 결과"}


def refine(state: State) -> dict:
    """피드백 기반 개선"""
    if state.get("feedback"):
        return {"result": f"{state['result']} + 피드백 반영: {state['feedback']}"}
    return state


graph = StateGraph(State)

graph.add_node("search", search)
graph.add_node("refine", refine)

graph.set_entry_point("search")
graph.add_edge("search", "refine")
graph.add_edge("refine", END)

memory = MemorySaver()

# search 노드 후에 인터럽트
app = graph.compile(
    checkpointer=memory,
    interrupt_after=["search"]
)

config = {"configurable": {"thread_id": "interrupt-after-thread"}}

# 1단계: search 후 중단
result = app.invoke({"query": "LangGraph", "result": None, "feedback": None}, config)
print(f"검색 결과: {result['result']}")

# 2단계: 피드백 추가 후 계속
# 상태 업데이트
app.update_state(config, {"feedback": "더 자세한 예제 필요"})

# 계속 실행
result = app.invoke(None, config)
print(f"최종 결과: {result['result']}")
