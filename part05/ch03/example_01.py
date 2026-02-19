from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional


class State(TypedDict):
    request: str
    analysis: Optional[str]
    approved: bool
    result: Optional[str]


def analyze_request(state: State) -> dict:
    """요청 분석"""
    return {"analysis": f"'{state['request']}' 분석 완료"}


def execute_action(state: State) -> dict:
    """승인된 작업 실행"""
    return {"result": f"실행됨: {state['request']}"}


def route_after_analysis(state: State):
    if state.get("approved"):
        return "execute"
    return "wait"  # 승인 대기


# 그래프 구성
graph = StateGraph(State)

graph.add_node("analyze", analyze_request)
graph.add_node("execute", execute_action)

graph.set_entry_point("analyze")

graph.add_conditional_edges(
    "analyze",
    route_after_analysis,
    {
        "execute": "execute",
        "wait": END  # 승인 대기 상태로 종료
    }
)

graph.add_edge("execute", END)

# 체크포인터 필수
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 1단계: 분석까지 실행
config = {"configurable": {"thread_id": "approval-thread"}}
result = app.invoke({
    "request": "서버 재시작",
    "analysis": None,
    "approved": False,
    "result": None
}, config)

print(f"분석 결과: {result['analysis']}")
print(f"승인 상태: {result['approved']}")

# 2단계: 사람이 승인
# (실제로는 UI에서 승인 버튼 클릭)
result = app.invoke({
    "request": "서버 재시작",
    "analysis": result['analysis'],
    "approved": True,  # 승인!
    "result": None
}, config)

print(f"실행 결과: {result['result']}")
