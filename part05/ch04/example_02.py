from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class PipelineState(TypedDict):
    data: str
    stages: Annotated[List[str], add]


def stage_clean(state: PipelineState) -> dict:
    """1단계: 정리"""
    cleaned = state["data"].strip().lower()
    return {"data": cleaned, "stages": ["clean"]}


def stage_tokenize(state: PipelineState) -> dict:
    """2단계: 토큰화"""
    tokens = state["data"].split()
    tokenized = f"[{', '.join(tokens)}]"
    return {"data": tokenized, "stages": ["tokenize"]}


def stage_analyze(state: PipelineState) -> dict:
    """3단계: 분석"""
    analysis = f"분석({state['data']})"
    return {"data": analysis, "stages": ["analyze"]}


def stage_format(state: PipelineState) -> dict:
    """4단계: 포맷"""
    formatted = f"결과: {state['data']}"
    return {"data": formatted, "stages": ["format"]}


graph = StateGraph(PipelineState)

# 파이프라인 단계 추가
stages = [
    ("clean", stage_clean),
    ("tokenize", stage_tokenize),
    ("analyze", stage_analyze),
    ("format", stage_format)
]

for name, func in stages:
    graph.add_node(name, func)

# 순차 연결
graph.set_entry_point("clean")
for i in range(len(stages) - 1):
    graph.add_edge(stages[i][0], stages[i + 1][0])
graph.add_edge(stages[-1][0], END)

app = graph.compile()

result = app.invoke({
    "data": "  Hello World  ",
    "stages": []
})

print(f"결과: {result['data']}")
print(f"단계: {result['stages']}")
