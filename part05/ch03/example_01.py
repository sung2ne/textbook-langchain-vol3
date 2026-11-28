from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
from typing import TypedDict, Optional


class State(TypedDict):
    request: str
    analysis: Optional[str]
    approved: bool
    result: Optional[str]


def analyze_request(state: State) -> dict:
    """요청 분석"""
    return {"analysis": f"'{state['request']}' 분석 완료"}


def ask_approval(state: State) -> dict:
    """사람의 승인을 기다림"""
    # 여기서 멈추고, 재개할 때 넘긴 값이 approved가 된다
    approved = interrupt(f"{state['analysis']}. 실행할까요?")
    return {"approved": approved}


def execute_action(state: State) -> dict:
    """승인된 작업 실행"""
    return {"result": f"실행됨: {state['request']}"}


def route_after_approval(state: State):
    if state.get("approved"):
        return "execute"
    return "cancel"


# 그래프 구성
graph = StateGraph(State)

graph.add_node("analyze", analyze_request)
graph.add_node("approval", ask_approval)
graph.add_node("execute", execute_action)

graph.set_entry_point("analyze")
graph.add_edge("analyze", "approval")

graph.add_conditional_edges(
    "approval",
    route_after_approval,
    {
        "execute": "execute",
        "cancel": END  # 거부하면 실행하지 않고 종료
    }
)

graph.add_edge("execute", END)

# 체크포인터 필수
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 1단계: 분석 후 승인 노드에서 멈춤
config = {"configurable": {"thread_id": "approval-thread"}}
result = app.invoke({
    "request": "서버 재시작",
    "analysis": None,
    "approved": False,
    "result": None
}, config)

print(f"분석 결과: {result['analysis']}")
print(f"질문: {result['__interrupt__'][0].value}")
print(f"다음 노드: {app.get_state(config).next}")

# 2단계: 사람이 승인
# (실제로는 UI에서 승인 버튼 클릭)
result = app.invoke(Command(resume=True), config)

print(f"승인 상태: {result['approved']}")
print(f"실행 결과: {result['result']}")
