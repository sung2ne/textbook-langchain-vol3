from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class NestedState(TypedDict):
    user_type: str
    subscription: str
    action: str
    result: str


def classify_user(state: NestedState) -> NestedState:
    return state


def premium_action(state: NestedState) -> NestedState:
    return {"result": "프리미엄 사용자 액션"}


def basic_action(state: NestedState) -> NestedState:
    return {"result": "기본 사용자 액션"}


def guest_action(state: NestedState) -> NestedState:
    return {"result": "게스트 액션"}


def admin_action(state: NestedState) -> NestedState:
    return {"result": "관리자 액션"}


def route_user(state: NestedState) -> Literal["premium", "basic", "guest", "admin"]:
    """사용자 타입 라우팅"""
    user_type = state["user_type"]

    if user_type == "admin":
        return "admin"

    if user_type == "member":
        if state["subscription"] == "premium":
            return "premium"
        return "basic"

    return "guest"


graph = StateGraph(NestedState)

graph.add_node("classify", classify_user)
graph.add_node("premium", premium_action)
graph.add_node("basic", basic_action)
graph.add_node("guest", guest_action)
graph.add_node("admin", admin_action)

graph.set_entry_point("classify")

graph.add_conditional_edges(
    "classify",
    route_user,
    {
        "premium": "premium",
        "basic": "basic",
        "guest": "guest",
        "admin": "admin"
    }
)

for node in ["premium", "basic", "guest", "admin"]:
    graph.add_edge(node, END)

app = graph.compile()

# 테스트
tests = [
    {"user_type": "admin", "subscription": "", "action": "", "result": ""},
    {"user_type": "member", "subscription": "premium", "action": "", "result": ""},
    {"user_type": "member", "subscription": "basic", "action": "", "result": ""},
    {"user_type": "guest", "subscription": "", "action": "", "result": ""},
]

for test in tests:
    result = app.invoke(test)
    print(f"{test['user_type']}/{test['subscription']} -> {result['result']}")
