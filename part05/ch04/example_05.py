from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class State(TypedDict):
    request: str
    user_role: str
    is_valid: bool
    has_permission: bool
    result: str


def validate_request(state: State) -> dict:
    """요청 유효성 검증"""
    is_valid = len(state["request"]) > 0 and len(state["request"]) < 1000
    return {"is_valid": is_valid}


def check_permission(state: State) -> dict:
    """권한 확인"""
    allowed_roles = ["admin", "manager", "operator"]
    has_perm = state["user_role"] in allowed_roles
    return {"has_permission": has_perm}


def process_request(state: State) -> dict:
    """요청 처리"""
    return {"result": f"처리됨: {state['request']}"}


def reject_invalid(state: State) -> dict:
    return {"result": "거부: 유효하지 않은 요청"}


def reject_unauthorized(state: State) -> dict:
    return {"result": f"거부: 권한 없음 (역할: {state['user_role']})"}


def route_validation(state: State) -> Literal["valid", "invalid"]:
    return "valid" if state["is_valid"] else "invalid"


def route_permission(state: State) -> Literal["allowed", "denied"]:
    return "allowed" if state["has_permission"] else "denied"


graph = StateGraph(State)

graph.add_node("validate", validate_request)
graph.add_node("check_perm", check_permission)
graph.add_node("process", process_request)
graph.add_node("reject_invalid", reject_invalid)
graph.add_node("reject_unauthorized", reject_unauthorized)

graph.set_entry_point("validate")

# 게이트 1: 유효성 검증
graph.add_conditional_edges(
    "validate",
    route_validation,
    {"valid": "check_perm", "invalid": "reject_invalid"}
)

# 게이트 2: 권한 확인
graph.add_conditional_edges(
    "check_perm",
    route_permission,
    {"allowed": "process", "denied": "reject_unauthorized"}
)

graph.add_edge("process", END)
graph.add_edge("reject_invalid", END)
graph.add_edge("reject_unauthorized", END)

app = graph.compile()

# 테스트 케이스
tests = [
    {"request": "데이터 조회", "user_role": "admin"},
    {"request": "데이터 조회", "user_role": "guest"},
    {"request": "", "user_role": "admin"},  # 빈 요청
]

for test in tests:
    result = app.invoke({
        **test,
        "is_valid": False,
        "has_permission": False,
        "result": ""
    })
    print(f"요청: '{test['request']}', 역할: {test['user_role']}")
    print(f"결과: {result['result']}\n")
