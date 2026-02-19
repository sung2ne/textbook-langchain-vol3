from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional
from operator import add


# 복합 상태
class WorkflowState(TypedDict):
    input_text: str
    processed_text: Optional[str]
    word_count: int
    steps_completed: Annotated[List[str], add]
    error: Optional[str]


# 노드 함수들
def validate_input(state: WorkflowState) -> dict:
    """입력 검증"""
    if not state["input_text"]:
        return {
            "error": "입력 텍스트가 비어있습니다",
            "steps_completed": ["validate: failed"]
        }
    return {"steps_completed": ["validate: passed"]}


def process_text(state: WorkflowState) -> dict:
    """텍스트 처리"""
    processed = state["input_text"].upper().strip()
    return {
        "processed_text": processed,
        "steps_completed": ["process: done"]
    }


def count_words(state: WorkflowState) -> dict:
    """단어 수 세기"""
    count = len(state["processed_text"].split())
    return {
        "word_count": count,
        "steps_completed": ["count: done"]
    }


def check_validation(state: WorkflowState):
    """검증 결과 확인"""
    if state.get("error"):
        return "end"
    return "process"


# 그래프 구성
graph = StateGraph(WorkflowState)

graph.add_node("validate", validate_input)
graph.add_node("process", process_text)
graph.add_node("count", count_words)

graph.set_entry_point("validate")

graph.add_conditional_edges(
    "validate",
    check_validation,
    {
        "process": "process",
        "end": END
    }
)

graph.add_edge("process", "count")
graph.add_edge("count", END)

app = graph.compile()

# 테스트
result = app.invoke({
    "input_text": "Hello World from LangGraph",
    "processed_text": None,
    "word_count": 0,
    "steps_completed": [],
    "error": None
})

print(f"처리된 텍스트: {result['processed_text']}")
print(f"단어 수: {result['word_count']}")
print(f"완료된 단계: {result['steps_completed']}")
