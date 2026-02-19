from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class LimitedState(TypedDict):
    input: str
    iteration: int
    max_iterations: int
    agent_outcome: str
    final_answer: str


def limited_agent(state: LimitedState) -> LimitedState:
    """반복 횟수 추적 에이전트"""
    return {
        "iteration": state["iteration"] + 1,
        "agent_outcome": f"Iteration {state['iteration'] + 1}"
    }


def should_continue_limited(state: LimitedState) -> Literal["continue", "stop"]:
    """반복 제한 확인"""
    if state["iteration"] >= state["max_iterations"]:
        return "stop"

    # 실제로는 Final Answer 확인
    if "Final Answer" in state["agent_outcome"]:
        return "stop"

    return "continue"


def force_stop(state: LimitedState) -> LimitedState:
    """강제 종료"""
    return {"final_answer": f"최대 반복 횟수 도달 ({state['max_iterations']}회)"}


# 그래프
limited_graph = StateGraph(LimitedState)

limited_graph.add_node("agent", limited_agent)
limited_graph.add_node("stop", force_stop)

limited_graph.set_entry_point("agent")

limited_graph.add_conditional_edges(
    "agent",
    should_continue_limited,
    {
        "continue": "agent",
        "stop": "stop"
    }
)

limited_graph.add_edge("stop", END)

limited_app = limited_graph.compile()

result = limited_app.invoke({
    "input": "테스트",
    "iteration": 0,
    "max_iterations": 5,
    "agent_outcome": "",
    "final_answer": ""
})
print(result)
