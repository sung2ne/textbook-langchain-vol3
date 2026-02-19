from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional


class State(TypedDict):
    task: str
    plan: Optional[str]
    executed: bool


def create_plan(state: State) -> dict:
    """계획 생성"""
    return {"plan": f"'{state['task']}' 실행 계획"}


def execute_plan(state: State) -> dict:
    """계획 실행"""
    return {"executed": True}


graph = StateGraph(State)

graph.add_node("plan", create_plan)
graph.add_node("execute", execute_plan)

graph.set_entry_point("plan")
graph.add_edge("plan", "execute")
graph.add_edge("execute", END)

memory = MemorySaver()

# execute 노드 전에 인터럽트
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["execute"]
)

config = {"configurable": {"thread_id": "interrupt-before-thread"}}

# 1단계: plan까지 실행 후 중단
result = app.invoke({"task": "데이터 백업", "plan": None, "executed": False}, config)
print(f"계획: {result['plan']}")
print(f"실행됨: {result['executed']}")  # False

# 상태 확인
state = app.get_state(config)
print(f"다음 노드: {state.next}")  # ('execute',)

# 2단계: 사람이 확인 후 계속 실행
result = app.invoke(None, config)  # None으로 계속
print(f"실행됨: {result['executed']}")  # True
