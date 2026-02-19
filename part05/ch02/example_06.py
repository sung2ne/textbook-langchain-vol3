from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Callable


class State(TypedDict):
    value: int
    operations: List[str]


def create_operation_subgraph(operation: str):
    """동적으로 서브그래프 생성"""

    operations_map = {
        "double": lambda x: x * 2,
        "square": lambda x: x ** 2,
        "add_one": lambda x: x + 1,
        "negate": lambda x: -x
    }

    def apply_operation(state: State) -> dict:
        op_func = operations_map.get(operation, lambda x: x)
        return {"value": op_func(state["value"])}

    sg = StateGraph(State)
    sg.add_node("apply", apply_operation)
    sg.set_entry_point("apply")
    sg.add_edge("apply", END)
    return sg.compile()


class DynamicProcessor:
    """동적 서브그래프 프로세서"""

    def __call__(self, state: State) -> dict:
        value = state["value"]

        for operation in state["operations"]:
            subgraph = create_operation_subgraph(operation)
            result = subgraph.invoke({"value": value, "operations": []})
            value = result["value"]

        return {"value": value}


main = StateGraph(State)
main.add_node("process", DynamicProcessor())
main.set_entry_point("process")
main.add_edge("process", END)

app = main.compile()

# 5 → double(10) → add_one(11) → square(121)
result = app.invoke({
    "value": 5,
    "operations": ["double", "add_one", "square"]
})
print(result)  # {'value': 121, 'operations': ['double', 'add_one', 'square']}
