from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    input_data: str
    results: Annotated[List[str], add]


# 서브그래프 A
def create_analyzer_a():
    def analyze(state: State) -> dict:
        # 길이 분석
        return {"results": [f"길이: {len(state['input_data'])}"]}

    sg = StateGraph(State)
    sg.add_node("analyze", analyze)
    sg.set_entry_point("analyze")
    sg.add_edge("analyze", END)
    return sg.compile()


# 서브그래프 B
def create_analyzer_b():
    def analyze(state: State) -> dict:
        # 단어 수 분석
        return {"results": [f"단어: {len(state['input_data'].split())}"]}

    sg = StateGraph(State)
    sg.add_node("analyze", analyze)
    sg.set_entry_point("analyze")
    sg.add_edge("analyze", END)
    return sg.compile()


# 서브그래프 C
def create_analyzer_c():
    def analyze(state: State) -> dict:
        # 대문자 수 분석
        uppers = sum(1 for c in state['input_data'] if c.isupper())
        return {"results": [f"대문자: {uppers}"]}

    sg = StateGraph(State)
    sg.add_node("analyze", analyze)
    sg.set_entry_point("analyze")
    sg.add_edge("analyze", END)
    return sg.compile()


def merge_results(state: State) -> dict:
    return state  # 결과는 이미 Annotated로 병합됨


# 메인 그래프
main = StateGraph(State)

main.add_node("analyzer_a", create_analyzer_a())
main.add_node("analyzer_b", create_analyzer_b())
main.add_node("analyzer_c", create_analyzer_c())
main.add_node("merge", merge_results)

# 병렬 실행을 위한 팬아웃
main.set_entry_point("analyzer_a")
main.add_edge("analyzer_a", "analyzer_b")
main.add_edge("analyzer_b", "analyzer_c")
main.add_edge("analyzer_c", "merge")
main.add_edge("merge", END)

app = main.compile()

result = app.invoke({
    "input_data": "Hello World From LangGraph",
    "results": []
})

print(result["results"])
# ['길이: 26', '단어: 4', '대문자: 4']
