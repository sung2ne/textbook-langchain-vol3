from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional
from operator import add


class WorkflowState(TypedDict):
    task_id: str
    steps_completed: Annotated[List[str], add]
    current_step: int
    total_steps: int
    result: Optional[str]


def execute_step(state: WorkflowState) -> dict:
    step_num = state["current_step"]
    print(f"작업 {state['task_id']}: Step {step_num} 실행 중...")

    return {
        "steps_completed": [f"step_{step_num}"],
        "current_step": step_num + 1
    }


def check_progress(state: WorkflowState):
    if state["current_step"] >= state["total_steps"]:
        return "complete"
    return "continue"


def finalize(state: WorkflowState) -> dict:
    return {"result": f"작업 완료: {len(state['steps_completed'])} 단계"}


# 그래프 구성
graph = StateGraph(WorkflowState)

graph.add_node("execute", execute_step)
graph.add_node("finalize", finalize)

graph.set_entry_point("execute")

graph.add_conditional_edges(
    "execute",
    check_progress,
    {
        "continue": "execute",
        "complete": "finalize"
    }
)

graph.add_edge("finalize", END)

# 체크포인터 설정
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 실행
config = {"configurable": {"thread_id": "workflow-1"}}

result = app.invoke({
    "task_id": "TASK-001",
    "steps_completed": [],
    "current_step": 0,
    "total_steps": 5,
    "result": None
}, config)

print(f"\n최종 결과: {result['result']}")
print(f"완료된 단계: {result['steps_completed']}")

# 상태 히스토리 확인
print("\n체크포인트 히스토리:")
for i, state in enumerate(app.get_state_history(config)):
    if i < 3:  # 처음 3개만
        print(f"  - Step {state.values.get('current_step', 0)}")
