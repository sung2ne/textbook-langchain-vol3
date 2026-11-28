from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Optional, Literal
from operator import add
from datetime import datetime


class WorkflowState(TypedDict):
    # 입력
    task_name: str
    task_data: dict

    # 처리 상태
    stage: str
    attempts: int
    max_attempts: int

    # 결과
    results: Annotated[List[str], add]
    final_output: Optional[str]
    error: Optional[str]

    # 메타데이터
    timestamps: Annotated[List[str], add]


def log_timestamp(stage: str) -> str:
    return f"{stage}: {datetime.now().strftime('%H:%M:%S')}"


def stage_validate(state: WorkflowState) -> dict:
    """1단계: 검증"""
    data = state["task_data"]

    if not data.get("input"):
        return {
            "error": "입력 데이터 없음",
            "stage": "failed",
            "timestamps": [log_timestamp("검증 실패")]
        }

    return {
        "stage": "transform",
        "results": ["검증 통과"],
        "timestamps": [log_timestamp("검증 완료")]
    }


def stage_transform(state: WorkflowState) -> dict:
    """2단계: 변환"""
    import random

    # 30% 확률로 실패 (재시도 테스트용)
    if random.random() < 0.3 and state["attempts"] < 2:
        return {
            "error": "변환 중 오류",
            "attempts": state["attempts"] + 1,
            "timestamps": [log_timestamp(f"변환 실패 (시도 {state['attempts'] + 1})")]
        }

    transformed = state["task_data"]["input"].upper()
    return {
        "task_data": {**state["task_data"], "transformed": transformed},
        "stage": "process",
        "results": [f"변환됨: {transformed}"],
        "error": None,
        "timestamps": [log_timestamp("변환 완료")]
    }


def stage_process(state: WorkflowState) -> dict:
    """3단계: 처리"""
    data = state["task_data"]
    processed = f"[{data['transformed']}]"

    return {
        "task_data": {**data, "processed": processed},
        "stage": "finalize",
        "results": [f"처리됨: {processed}"],
        "timestamps": [log_timestamp("처리 완료")]
    }


def stage_finalize(state: WorkflowState) -> dict:
    """4단계: 완료"""
    return {
        "final_output": state["task_data"]["processed"],
        "stage": "completed",
        "results": ["완료"],
        "timestamps": [log_timestamp("완료")]
    }


def handle_error(state: WorkflowState) -> dict:
    """에러 처리"""
    return {
        "final_output": f"오류: {state['error']}",
        "stage": "failed",
        "timestamps": [log_timestamp("오류 처리")]
    }


def route_stage(state: WorkflowState) -> str:
    # 검증 실패는 재시도하지 않음
    if state["stage"] == "failed":
        return "failed"

    # 에러 체크
    if state.get("error"):
        if state["attempts"] < state["max_attempts"]:
            return "transform"  # 재시도
        return "error"

    return state["stage"]


graph = StateGraph(WorkflowState)

graph.add_node("validate", stage_validate)
graph.add_node("transform", stage_transform)
graph.add_node("process", stage_process)
graph.add_node("finalize", stage_finalize)
graph.add_node("error", handle_error)

graph.set_entry_point("validate")

# validate 후 라우팅
graph.add_conditional_edges(
    "validate",
    route_stage,
    {
        "transform": "transform",
        "failed": "error"
    }
)

# transform 후 라우팅 (재시도 또는 다음)
graph.add_conditional_edges(
    "transform",
    route_stage,
    {
        "transform": "transform",  # 재시도
        "process": "process",
        "error": "error"
    }
)

graph.add_edge("process", "finalize")
graph.add_edge("finalize", END)
graph.add_edge("error", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 실행
config = {"configurable": {"thread_id": "workflow-demo"}}

result = app.invoke({
    "task_name": "데이터 처리",
    "task_data": {"input": "hello world"},
    "stage": "validate",
    "attempts": 0,
    "max_attempts": 3,
    "results": [],
    "final_output": None,
    "error": None,
    "timestamps": [log_timestamp("시작")]
}, config)

print("=== 워크플로우 결과 ===")
print(f"최종 출력: {result['final_output']}")
print(f"상태: {result['stage']}")
print(f"시도 횟수: {result['attempts']}")
print(f"\n결과 로그:")
for r in result['results']:
    print(f"  - {r}")
print(f"\n타임스탬프:")
for t in result['timestamps']:
    print(f"  - {t}")
