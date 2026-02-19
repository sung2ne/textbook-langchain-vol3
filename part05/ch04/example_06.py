from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    input_data: str
    analysis_a: str
    analysis_b: str
    analysis_c: str
    merged_result: str


def prepare(state: State) -> dict:
    """입력 준비"""
    return state


def analyze_a(state: State) -> dict:
    """분석 A: 길이"""
    return {"analysis_a": f"길이: {len(state['input_data'])}"}


def analyze_b(state: State) -> dict:
    """분석 B: 단어 수"""
    return {"analysis_b": f"단어: {len(state['input_data'].split())}"}


def analyze_c(state: State) -> dict:
    """분석 C: 대문자 수"""
    uppers = sum(1 for c in state['input_data'] if c.isupper())
    return {"analysis_c": f"대문자: {uppers}"}


def merge(state: State) -> dict:
    """결과 병합"""
    results = [
        state["analysis_a"],
        state["analysis_b"],
        state["analysis_c"]
    ]
    return {"merged_result": " | ".join(results)}


graph = StateGraph(State)

graph.add_node("prepare", prepare)
graph.add_node("analyze_a", analyze_a)
graph.add_node("analyze_b", analyze_b)
graph.add_node("analyze_c", analyze_c)
graph.add_node("merge", merge)

# 팬아웃: prepare → 여러 분석
graph.set_entry_point("prepare")
graph.add_edge("prepare", "analyze_a")
graph.add_edge("prepare", "analyze_b")
graph.add_edge("prepare", "analyze_c")

# 팬인: 여러 분석 → merge
graph.add_edge("analyze_a", "merge")
graph.add_edge("analyze_b", "merge")
graph.add_edge("analyze_c", "merge")

graph.add_edge("merge", END)

app = graph.compile()

result = app.invoke({
    "input_data": "Hello World From LangGraph",
    "analysis_a": "",
    "analysis_b": "",
    "analysis_c": "",
    "merged_result": ""
})

print(result["merged_result"])
# 길이: 26 | 단어: 4 | 대문자: 4
