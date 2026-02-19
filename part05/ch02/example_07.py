from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional


# 공통 검증 서브그래프
class ValidationState(TypedDict):
    data: str
    is_valid: bool
    error: Optional[str]


def create_validation_subgraph():
    """재사용 가능한 검증 서브그래프"""

    def check_not_empty(state: ValidationState) -> dict:
        if not state["data"].strip():
            return {"is_valid": False, "error": "빈 데이터"}
        return {"is_valid": True}

    def check_length(state: ValidationState) -> dict:
        if not state["is_valid"]:
            return state
        if len(state["data"]) > 100:
            return {"is_valid": False, "error": "너무 긴 데이터"}
        return {"is_valid": True}

    sg = StateGraph(ValidationState)
    sg.add_node("check_empty", check_not_empty)
    sg.add_node("check_length", check_length)

    sg.set_entry_point("check_empty")
    sg.add_edge("check_empty", "check_length")
    sg.add_edge("check_length", END)

    return sg.compile()


# 여러 곳에서 재사용
validation_graph = create_validation_subgraph()


# 사용 예 1: 사용자 입력 검증
class UserInputState(TypedDict):
    user_input: str
    validated: bool
    error: Optional[str]


class UserInputValidator:
    def __call__(self, state: UserInputState) -> dict:
        result = validation_graph.invoke({
            "data": state["user_input"],
            "is_valid": True,
            "error": None
        })
        return {
            "validated": result["is_valid"],
            "error": result["error"]
        }


# 사용 예 2: API 응답 검증
class APIResponseState(TypedDict):
    response: str
    is_valid: bool
    error: Optional[str]


class APIResponseValidator:
    def __call__(self, state: APIResponseState) -> dict:
        result = validation_graph.invoke({
            "data": state["response"],
            "is_valid": True,
            "error": None
        })
        return {
            "is_valid": result["is_valid"],
            "error": result["error"]
        }


# 테스트
user_graph = StateGraph(UserInputState)
user_graph.add_node("validate", UserInputValidator())
user_graph.set_entry_point("validate")
user_graph.add_edge("validate", END)

app1 = user_graph.compile()
print(app1.invoke({"user_input": "hello", "validated": False, "error": None}))
print(app1.invoke({"user_input": "", "validated": False, "error": None}))
