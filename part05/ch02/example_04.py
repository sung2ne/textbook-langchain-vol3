from langgraph.graph import StateGraph, END
from typing import TypedDict


class State(TypedDict):
    value: int


# 레벨 3 서브그래프 (가장 깊음)
def create_level3():
    def multiply(state: State) -> dict:
        return {"value": state["value"] * 3}

    sg = StateGraph(State)
    sg.add_node("multiply", multiply)
    sg.set_entry_point("multiply")
    sg.add_edge("multiply", END)
    return sg.compile()


# 레벨 2 서브그래프
def create_level2():
    def add(state: State) -> dict:
        return {"value": state["value"] + 5}

    level3 = create_level3()

    sg = StateGraph(State)
    sg.add_node("add", add)
    sg.add_node("level3", level3)  # 중첩

    sg.set_entry_point("add")
    sg.add_edge("add", "level3")
    sg.add_edge("level3", END)
    return sg.compile()


# 레벨 1 (메인)
def create_level1():
    def init(state: State) -> dict:
        return {"value": state["value"] + 1}

    level2 = create_level2()

    sg = StateGraph(State)
    sg.add_node("init", init)
    sg.add_node("level2", level2)  # 중첩

    sg.set_entry_point("init")
    sg.add_edge("init", "level2")
    sg.add_edge("level2", END)
    return sg.compile()


app = create_level1()

# 실행: 10 → +1 → +5 → *3 = 48
result = app.invoke({"value": 10})
print(result)  # {'value': 48}
