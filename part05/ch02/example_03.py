from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class State(TypedDict):
    task_type: str
    data: str
    result: str


# 서브그래프 A: 텍스트 처리
def create_text_subgraph():
    def clean(state: State) -> dict:
        return {"result": state["data"].strip().lower()}

    def format_text(state: State) -> dict:
        return {"result": f"[TEXT] {state['result']}"}

    sg = StateGraph(State)
    sg.add_node("clean", clean)
    sg.add_node("format", format_text)
    sg.set_entry_point("clean")
    sg.add_edge("clean", "format")
    sg.add_edge("format", END)
    return sg.compile()


# 서브그래프 B: 숫자 처리
def create_number_subgraph():
    def parse(state: State) -> dict:
        return {"result": str(int(state["data"]) * 2)}

    def format_number(state: State) -> dict:
        return {"result": f"[NUMBER] {state['result']}"}

    sg = StateGraph(State)
    sg.add_node("parse", parse)
    sg.add_node("format", format_number)
    sg.set_entry_point("parse")
    sg.add_edge("parse", "format")
    sg.add_edge("format", END)
    return sg.compile()


# 라우팅 함수
def route_by_type(state: State) -> Literal["text", "number"]:
    if state["task_type"] == "text":
        return "text"
    return "number"


# 메인 그래프
main = StateGraph(State)

main.add_node("text", create_text_subgraph())
main.add_node("number", create_number_subgraph())

main.set_conditional_entry_point(
    route_by_type,
    {"text": "text", "number": "number"}
)

main.add_edge("text", END)
main.add_edge("number", END)

app = main.compile()

# 텍스트 처리
print(app.invoke({"task_type": "text", "data": "  HELLO  ", "result": ""}))
# {'task_type': 'text', 'data': '  HELLO  ', 'result': '[TEXT] hello'}

# 숫자 처리
print(app.invoke({"task_type": "number", "data": "21", "result": ""}))
# {'task_type': 'number', 'data': '21', 'result': '[NUMBER] 42'}
