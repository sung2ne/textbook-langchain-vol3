from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class RoundRobinState(TypedDict):
    topic: str
    current_speaker: int
    speakers: List[str]
    round: int
    max_rounds: int
    discussion: Annotated[List[str], add]
    conclusion: str


def moderator(state: RoundRobinState) -> dict:
    """사회자: 다음 발언자 지정"""
    speakers = state["speakers"]
    current = state["current_speaker"]
    round_num = state["round"]

    next_speaker = (current + 1) % len(speakers)
    new_round = round_num + (1 if next_speaker == 0 else 0)

    # 마지막 라운드가 끝났으면 차례 안내 없이 라운드만 넘긴다
    if new_round > state["max_rounds"]:
        return {"round": new_round}

    return {
        "current_speaker": next_speaker,
        "round": new_round,
        "discussion": [f"[라운드 {new_round}] {speakers[next_speaker]}의 차례"]
    }


def agent_a(state: RoundRobinState) -> dict:
    """에이전트 A 발언"""
    return {"discussion": [f"A: '{state['topic']}'에 대해 기술적 관점에서..."]}


def agent_b(state: RoundRobinState) -> dict:
    """에이전트 B 발언"""
    return {"discussion": [f"B: '{state['topic']}'에 대해 비즈니스 관점에서..."]}


def agent_c(state: RoundRobinState) -> dict:
    """에이전트 C 발언"""
    return {"discussion": [f"C: '{state['topic']}'에 대해 사용자 관점에서..."]}


def conclude(state: RoundRobinState) -> dict:
    """결론 도출"""
    # 사회자의 차례 안내는 빼고 에이전트 발언만 센다
    opinions = [d for d in state["discussion"] if not d.startswith("[라운드")]
    return {"conclusion": f"토론 완료: {len(opinions)}개 의견 수렴"}


def route_speaker(state: RoundRobinState) -> str:
    if state["round"] > state["max_rounds"]:
        return "conclude"

    speakers = state["speakers"]
    current = state["current_speaker"]
    return f"agent_{speakers[current].lower()}"


graph = StateGraph(RoundRobinState)

graph.add_node("moderator", moderator)
graph.add_node("agent_a", agent_a)
graph.add_node("agent_b", agent_b)
graph.add_node("agent_c", agent_c)
graph.add_node("conclude", conclude)

graph.set_entry_point("moderator")

graph.add_conditional_edges(
    "moderator",
    route_speaker,
    {
        "agent_a": "agent_a",
        "agent_b": "agent_b",
        "agent_c": "agent_c",
        "conclude": "conclude"
    }
)

# 발언 후 사회자로
for agent in ["agent_a", "agent_b", "agent_c"]:
    graph.add_edge(agent, "moderator")

graph.add_edge("conclude", END)

app = graph.compile()

result = app.invoke({
    "topic": "AI 서비스 출시 전략",
    "current_speaker": -1,
    "speakers": ["A", "B", "C"],
    "round": 0,
    "max_rounds": 2,
    "discussion": [],
    "conclusion": ""
})

print("토론 내용:")
for d in result["discussion"][:6]:  # 처음 6개만
    print(f"  {d}")
print(f"\n{result['conclusion']}")
