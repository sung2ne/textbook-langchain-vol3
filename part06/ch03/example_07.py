from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Dict, Optional
from operator import add
from datetime import datetime


class CollaborationState(TypedDict):
    # 프로젝트 정보
    project_name: str
    objective: str

    # 팀 구성
    team_members: List[str]
    current_speaker: int

    # 협업 데이터
    contributions: Dict[str, List[str]]
    feedback_queue: Annotated[List[str], add]
    decisions: Annotated[List[str], add]

    # 진행 상태
    phase: str  # ideation, discussion, decision
    iteration: int
    max_iterations: int

    # 결과
    final_plan: str


def facilitator(state: CollaborationState) -> dict:
    """퍼실리테이터: 회의 진행"""
    phase = state["phase"]
    iteration = state["iteration"]
    max_iterations = state["max_iterations"]

    if phase == "ideation":
        if iteration >= max_iterations:
            return {
                "phase": "discussion",
                "iteration": 0,
                "current_speaker": 0,
                "decisions": ["[퍼실리테이터] 아이디어 수집 완료, 토론 시작"]
            }
    elif phase == "discussion":
        if iteration >= max_iterations:
            return {
                "phase": "decision",
                "iteration": 0,
                "current_speaker": 0,
                "decisions": ["[퍼실리테이터] 토론 완료, 의사결정 시작"]
            }

    # 다음 발언자
    next_speaker = (state["current_speaker"] + 1) % len(state["team_members"])
    return {"current_speaker": next_speaker}


def team_member_contribute(member_name: str, expertise: str):
    """팀원 기여"""

    def contribute(state: CollaborationState) -> dict:
        phase = state["phase"]
        project = state["project_name"]
        contributions = state["contributions"].copy()

        if member_name not in contributions:
            contributions[member_name] = []

        if phase == "ideation":
            idea = f"[{member_name}] {expertise} 관점 아이디어: {project} 개선안"
            contributions[member_name].append(idea)
            return {
                "contributions": contributions,
                "feedback_queue": [idea]
            }

        elif phase == "discussion":
            # 다른 아이디어에 피드백
            all_ideas = [i for ideas in contributions.values() for i in ideas]
            if all_ideas:
                feedback = f"[{member_name}] {all_ideas[0]}에 대한 피드백: 좋은 방향이나 구체화 필요"
                return {"feedback_queue": [feedback]}

        elif phase == "decision":
            vote = f"[{member_name}] 투표: 1안 지지"
            return {"decisions": [vote]}

        return {}

    return contribute


def decision_maker(state: CollaborationState) -> dict:
    """의사결정"""
    contributions = state["contributions"]
    decisions = state["decisions"]

    # 가장 많이 지지받은 안 선택
    plan = f"""
=== {state['project_name']} 최종 계획 ===

목표: {state['objective']}

기여자:
{chr(10).join([f'- {m}: {len(c)}개 기여' for m, c in contributions.items()])}

결정 사항:
{chr(10).join(decisions[-5:])}

다음 단계: 실행 계획 수립
"""
    return {"final_plan": plan.strip(), "phase": "completed"}


def route_phase(state: CollaborationState) -> str:
    if state["phase"] == "completed":
        return "end"

    # 투표가 한 바퀴 돌면 의사결정으로
    if state["phase"] == "decision" and state["iteration"] >= state["max_iterations"]:
        return "decide"

    members = state["team_members"]
    current = state["current_speaker"]

    # 팀원 노드로 라우팅
    return f"member_{current}"


def update_iteration(state: CollaborationState) -> dict:
    """반복 업데이트"""
    return {"iteration": state["iteration"] + 1}


# 그래프 구성
graph = StateGraph(CollaborationState)

# 노드 추가
graph.add_node("facilitator", facilitator)
graph.add_node("update", update_iteration)
graph.add_node("decide", decision_maker)

# 팀원 노드 (3명)
team = [
    ("member_0", "기술", "tech"),
    ("member_1", "디자인", "design"),
    ("member_2", "비즈니스", "business")
]

for node_name, name, expertise in team:
    graph.add_node(node_name, team_member_contribute(name, expertise))

graph.set_entry_point("facilitator")

# 라우팅
graph.add_conditional_edges(
    "facilitator",
    route_phase,
    {
        "member_0": "member_0",
        "member_1": "member_1",
        "member_2": "member_2",
        "decide": "decide",
        "end": END
    }
)

# 팀원 → 업데이트 → 퍼실리테이터
for node_name, _, _ in team:
    graph.add_edge(node_name, "update")

graph.add_edge("update", "facilitator")
graph.add_edge("decide", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 실행
config = {"configurable": {"thread_id": "collab-session-1"}}

result = app.invoke({
    "project_name": "AI 고객 서비스 플랫폼",
    "objective": "고객 만족도 20% 향상",
    "team_members": ["기술", "디자인", "비즈니스"],
    "current_speaker": -1,  # 첫 진행에서 0번 팀원부터
    "contributions": {},
    "feedback_queue": [],
    "decisions": [],
    "phase": "ideation",
    "iteration": 0,
    "max_iterations": 3,
    "final_plan": ""
}, config)

print(result["final_plan"])
