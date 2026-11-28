from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional, Literal
from operator import add


# 공통 상태
class PipelineState(TypedDict):
    input_text: str
    stages_completed: Annotated[List[str], add]
    result: Optional[str]
    error: Optional[str]


# 서브그래프 입력 스키마: 부모의 단계 기록(stages_completed)은 물려받지 않는다
class StageInput(TypedDict):
    input_text: str


# 전처리 서브그래프
def create_preprocessing_subgraph():
    def clean(state: PipelineState) -> dict:
        cleaned = state["input_text"].strip().lower()
        return {"input_text": cleaned, "stages_completed": ["clean"]}

    def normalize(state: PipelineState) -> dict:
        normalized = " ".join(state["input_text"].split())
        return {"input_text": normalized, "stages_completed": ["normalize"]}

    sg = StateGraph(PipelineState, input_schema=StageInput)
    sg.add_node("clean", clean)
    sg.add_node("normalize", normalize)

    sg.set_entry_point("clean")
    sg.add_edge("clean", "normalize")
    sg.add_edge("normalize", END)

    return sg.compile()


# 분석 서브그래프
def create_analysis_subgraph():
    def analyze(state: PipelineState) -> dict:
        text = state["input_text"]
        analysis = f"단어 {len(text.split())}개, 글자 {len(text)}개"
        return {"result": analysis, "stages_completed": ["analyze"]}

    sg = StateGraph(PipelineState, input_schema=StageInput)
    sg.add_node("analyze", analyze)
    sg.set_entry_point("analyze")
    sg.add_edge("analyze", END)
    return sg.compile()


# 검증 서브그래프
def create_validation_subgraph():
    def validate(state: PipelineState) -> dict:
        if len(state["input_text"]) < 3:
            return {"error": "입력이 너무 짧습니다", "stages_completed": ["validate_fail"]}
        return {"stages_completed": ["validate_pass"]}

    sg = StateGraph(PipelineState, input_schema=StageInput)
    sg.add_node("validate", validate)
    sg.set_entry_point("validate")
    sg.add_edge("validate", END)
    return sg.compile()


# 라우팅
def route_after_validation(state: PipelineState) -> Literal["analyze", "error"]:
    if state.get("error"):
        return "error"
    return "analyze"


def handle_error(state: PipelineState) -> dict:
    return {"result": f"오류: {state['error']}"}


# 메인 파이프라인
main = StateGraph(PipelineState)

main.add_node("preprocess", create_preprocessing_subgraph())
main.add_node("validate", create_validation_subgraph())
main.add_node("analyze", create_analysis_subgraph())
main.add_node("error", handle_error)

main.set_entry_point("preprocess")
main.add_edge("preprocess", "validate")

main.add_conditional_edges(
    "validate",
    route_after_validation,
    {"analyze": "analyze", "error": "error"}
)

main.add_edge("analyze", END)
main.add_edge("error", END)

app = main.compile()

# 테스트
print("=== 정상 케이스 ===")
result = app.invoke({
    "input_text": "  Hello   World  from   LangGraph  ",
    "stages_completed": [],
    "result": None,
    "error": None
})
print(f"결과: {result['result']}")
print(f"완료된 단계: {result['stages_completed']}")

print("\n=== 에러 케이스 ===")
result = app.invoke({
    "input_text": "hi",
    "stages_completed": [],
    "result": None,
    "error": None
})
print(f"결과: {result['result']}")
print(f"완료된 단계: {result['stages_completed']}")
