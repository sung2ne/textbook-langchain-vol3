from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
from operator import add


# 1. 상태 정의
class State(TypedDict):
    messages: Annotated[list, add]
    current_step: str


# 2. 노드 함수
def node_a(state: State) -> dict:
    return {
        "messages": ["A 실행됨"],
        "current_step": "a"
    }


def node_b(state: State) -> dict:
    return {
        "messages": ["B 실행됨"],
        "current_step": "b"
    }


# 3. 라우팅 함수
def router(state: State) -> str:
    if len(state["messages"]) < 3:
        return "continue"
    return "end"


# 4. 그래프 구축
graph = StateGraph(State)

graph.add_node("a", node_a)
graph.add_node("b", node_b)

graph.set_entry_point("a")
graph.add_edge("a", "b")
graph.add_conditional_edges("b", router, {"continue": "a", "end": END})

# 5. 컴파일 및 실행
app = graph.compile()
# result = app.invoke({"messages": [], "current_step": ""})
