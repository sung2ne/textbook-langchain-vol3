from typing import Annotated, List, TypedDict
from operator import add
from langgraph.graph import StateGraph, END


# Annotated로 리듀서 지정
class AnnotatedState(TypedDict):
    # 숫자는 덮어쓰기
    value: int

    # 리스트는 합치기 (add 연산자)
    messages: Annotated[List[str], add]


def node_a(state: AnnotatedState) -> AnnotatedState:
    return {
        "value": 10,
        "messages": ["노드 A 실행"]
    }


def node_b(state: AnnotatedState) -> AnnotatedState:
    return {
        "value": 20,
        "messages": ["노드 B 실행"]
    }


graph = StateGraph(AnnotatedState)
graph.add_node("a", node_a)
graph.add_node("b", node_b)

graph.set_entry_point("a")
graph.add_edge("a", "b")
graph.add_edge("b", END)

app = graph.compile()

result = app.invoke({"value": 0, "messages": []})
print(result)
# {
#   'value': 20,  # 마지막 값으로 덮어쓰기
#   'messages': ['노드 A 실행', '노드 B 실행']  # 합쳐짐
# }
