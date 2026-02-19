from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Annotated, List
from operator import add


class State(TypedDict):
    messages: Annotated[List[str], add]
    step: int


def step_a(state: State) -> dict:
    return {"messages": ["A 완료"], "step": 1}


def step_b(state: State) -> dict:
    return {"messages": ["B 완료"], "step": 2}


def step_c(state: State) -> dict:
    return {"messages": ["C 완료"], "step": 3}


# 그래프 생성
graph = StateGraph(State)

graph.add_node("a", step_a)
graph.add_node("b", step_b)
graph.add_node("c", step_c)

graph.set_entry_point("a")
graph.add_edge("a", "b")
graph.add_edge("b", "c")
graph.add_edge("c", END)

# 체크포인터 설정
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 설정에 thread_id 필요
config = {"configurable": {"thread_id": "thread-1"}}

# 실행
result = app.invoke({"messages": [], "step": 0}, config)
print(result)
