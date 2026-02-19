from langgraph.graph import StateGraph, END
from typing import TypedDict


class StreamState(TypedDict):
    messages: list


def step1(state: StreamState) -> StreamState:
    return {"messages": state["messages"] + ["Step 1 완료"]}


def step2(state: StreamState) -> StreamState:
    return {"messages": state["messages"] + ["Step 2 완료"]}


def step3(state: StreamState) -> StreamState:
    return {"messages": state["messages"] + ["Step 3 완료"]}


# 그래프
graph = StateGraph(StreamState)

graph.add_node("step1", step1)
graph.add_node("step2", step2)
graph.add_node("step3", step3)

graph.set_entry_point("step1")
graph.add_edge("step1", "step2")
graph.add_edge("step2", "step3")
graph.add_edge("step3", END)

app = graph.compile()

# 스트리밍 실행
for output in app.stream({"messages": []}):
    print(output)
    print("-" * 30)
