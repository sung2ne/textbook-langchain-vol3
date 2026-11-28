from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Annotated
from operator import add
import random


class BrainstormState(TypedDict):
    topic: str
    ideas: Annotated[List[str], add]
    votes: Dict[str, int]
    round: int
    max_rounds: int
    best_idea: str


def idea_generator(agent_id: str, specialty: str):
    """아이디어 생성자"""

    def generate(state: BrainstormState) -> dict:
        topic = state["topic"]
        round_num = state["round"]

        # 전문 분야에 따른 아이디어
        ideas_pool = {
            "tech": [
                f"AI 기반 {topic} 솔루션",
                f"클라우드 {topic} 플랫폼",
                f"자동화된 {topic} 시스템"
            ],
            "design": [
                f"사용자 중심 {topic} 인터페이스",
                f"직관적인 {topic} 경험",
                f"모바일 우선 {topic} 디자인"
            ],
            "business": [
                f"구독 기반 {topic} 모델",
                f"B2B {topic} 제휴",
                f"프리미엄 {topic} 패키지"
            ]
        }

        idea = ideas_pool[specialty][min(round_num, 2)]
        return {"ideas": [f"[{agent_id}] {idea}"]}

    return generate


def voting_round(state: BrainstormState) -> dict:
    """투표"""
    ideas = state["ideas"]
    votes = {}

    for idea in ideas:
        # 랜덤 투표 (실제로는 LLM 평가)
        votes[idea] = random.randint(1, 5)

    return {"votes": votes, "round": state["round"] + 1}


def select_best(state: BrainstormState) -> dict:
    """최고 아이디어 선정"""
    votes = state["votes"]

    if votes:
        best = max(votes.items(), key=lambda x: x[1])
        return {"best_idea": f"{best[0]} (점수: {best[1]})"}

    return {"best_idea": "선정된 아이디어 없음"}


def check_rounds(state: BrainstormState):
    if state["round"] >= state["max_rounds"]:
        return "select"
    return "continue"


graph = StateGraph(BrainstormState)

# 아이디어 생성자들
graph.add_node("tech_gen", idea_generator("기술팀", "tech"))
graph.add_node("design_gen", idea_generator("디자인팀", "design"))
graph.add_node("business_gen", idea_generator("사업팀", "business"))
graph.add_node("vote", voting_round)
graph.add_node("select", select_best)

graph.set_entry_point("tech_gen")

# 순차 아이디어 생성
graph.add_edge("tech_gen", "design_gen")
graph.add_edge("design_gen", "business_gen")
graph.add_edge("business_gen", "vote")

graph.add_conditional_edges(
    "vote",
    check_rounds,
    {"continue": "tech_gen", "select": "select"}
)

graph.add_edge("select", END)

app = graph.compile()

result = app.invoke({
    "topic": "고객 서비스",
    "ideas": [],
    "votes": {},
    "round": 0,
    "max_rounds": 2,
    "best_idea": ""
})

print(f"브레인스토밍 주제: {result['topic']}")
print(f"\n제안된 아이디어:")
for idea in result["ideas"]:
    print(f"  {idea}")
print(f"\n최고 아이디어: {result['best_idea']}")
