from langgraph.graph import StateGraph, END
from typing import TypedDict


# 1. 상태 정의
class State(TypedDict):
    message: str
    count: int


# 2. 노드 함수 정의
def node_a(state: State) -> State:
    """노드 A: 메시지 변환"""
    return {
        "message": state["message"].upper(),
        "count": state["count"] + 1
    }


def node_b(state: State) -> State:
    """노드 B: 메시지에 추가"""
    return {
        "message": state["message"] + "!",
        "count": state["count"] + 1
    }


# 3. 그래프 생성
graph = StateGraph(State)

# 4. 노드 추가
graph.add_node("node_a", node_a)
graph.add_node("node_b", node_b)

# 5. 엣지 추가
graph.set_entry_point("node_a")  # 시작점
graph.add_edge("node_a", "node_b")  # A → B
graph.add_edge("node_b", END)  # B → 종료

# 6. 컴파일
app = graph.compile()

# 7. 실행
result = app.invoke({
    "message": "hello",
    "count": 0
})

print(result)
# {'message': 'HELLO!', 'count': 2}
