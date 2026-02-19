from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict
from operator import add


class ConsensusState(TypedDict):
    proposal: str
    votes: Dict[str, str]  # agent -> vote
    comments: Annotated[List[str], add]
    round: int
    max_rounds: int
    consensus_reached: bool
    final_decision: str


def agent_voter(agent_name: str, tendency: str):
    """투표 에이전트 생성"""

    def vote(state: ConsensusState) -> dict:
        proposal = state["proposal"].lower()
        round_num = state["round"]

        # 성향에 따른 투표 (실제로는 LLM으로 결정)
        if tendency == "progressive":
            vote_result = "찬성" if "혁신" in proposal or "새로운" in proposal else "조건부 찬성"
        elif tendency == "conservative":
            vote_result = "반대" if "위험" in proposal else "조건부 찬성"
        else:
            vote_result = "찬성"

        # 라운드가 진행되면 합의 쪽으로
        if round_num > 1:
            vote_result = "찬성"

        new_votes = state["votes"].copy()
        new_votes[agent_name] = vote_result

        return {
            "votes": new_votes,
            "comments": [f"{agent_name}: {vote_result} (라운드 {round_num + 1})"]
        }

    return vote


def check_consensus(state: ConsensusState) -> dict:
    """합의 확인"""
    votes = state["votes"]

    # 전원 찬성 확인
    all_agree = all(v in ["찬성", "조건부 찬성"] for v in votes.values())

    if all_agree:
        return {
            "consensus_reached": True,
            "comments": ["합의 도달!"]
        }

    return {
        "round": state["round"] + 1,
        "consensus_reached": False,
        "comments": ["합의 미달, 재투표 진행"]
    }


def finalize_decision(state: ConsensusState) -> dict:
    """최종 결정"""
    if state["consensus_reached"]:
        decision = f"승인: '{state['proposal']}'"
    else:
        # 다수결
        yes_count = sum(1 for v in state["votes"].values() if "찬성" in v)
        total = len(state["votes"])
        if yes_count > total / 2:
            decision = f"다수결 승인: '{state['proposal']}'"
        else:
            decision = f"기각: '{state['proposal']}'"

    return {"final_decision": decision}


def route_consensus(state: ConsensusState):
    if state["consensus_reached"]:
        return "finalize"
    if state["round"] >= state["max_rounds"]:
        return "finalize"
    return "revote"


graph = StateGraph(ConsensusState)

# 투표 에이전트들
graph.add_node("voter_a", agent_voter("에이전트A", "progressive"))
graph.add_node("voter_b", agent_voter("에이전트B", "conservative"))
graph.add_node("voter_c", agent_voter("에이전트C", "neutral"))
graph.add_node("check", check_consensus)
graph.add_node("finalize", finalize_decision)

graph.set_entry_point("voter_a")
graph.add_edge("voter_a", "voter_b")
graph.add_edge("voter_b", "voter_c")
graph.add_edge("voter_c", "check")

graph.add_conditional_edges(
    "check",
    route_consensus,
    {"revote": "voter_a", "finalize": "finalize"}
)

graph.add_edge("finalize", END)

app = graph.compile()

result = app.invoke({
    "proposal": "새로운 AI 기술 도입",
    "votes": {},
    "comments": [],
    "round": 0,
    "max_rounds": 3,
    "consensus_reached": False,
    "final_decision": ""
})

print(f"제안: {result['proposal']}")
print(f"\n투표 결과: {result['votes']}")
print(f"합의 도달: {result['consensus_reached']}")
print(f"최종 결정: {result['final_decision']}")
