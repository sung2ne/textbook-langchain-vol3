from langgraph.graph import StateGraph, END
from typing import TypedDict


class State(TypedDict):
    value: int
    processed: bool


# 서브그래프 정의
def create_processing_subgraph():
    """처리 서브그래프 생성"""

    def double(state: State) -> dict:
        return {"value": state["value"] * 2}

    def add_ten(state: State) -> dict:
        return {"value": state["value"] + 10}

    subgraph = StateGraph(State)
    subgraph.add_node("double", double)
    subgraph.add_node("add_ten", add_ten)

    subgraph.set_entry_point("double")
    subgraph.add_edge("double", "add_ten")
    subgraph.add_edge("add_ten", END)

    return subgraph.compile()


# 메인 그래프
def validate(state: State) -> dict:
    return {"processed": False}


def finalize(state: State) -> dict:
    return {"processed": True}


# 서브그래프 인스턴스
processing = create_processing_subgraph()

# 메인 그래프 구성
main_graph = StateGraph(State)

main_graph.add_node("validate", validate)
main_graph.add_node("processing", processing)  # 서브그래프를 노드로 추가
main_graph.add_node("finalize", finalize)

main_graph.set_entry_point("validate")
main_graph.add_edge("validate", "processing")
main_graph.add_edge("processing", "finalize")
main_graph.add_edge("finalize", END)

app = main_graph.compile()

# 실행
result = app.invoke({"value": 5, "processed": False})
print(result)  # {'value': 20, 'processed': True}  # (5 * 2) + 10 = 20
