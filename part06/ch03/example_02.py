from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional
from operator import add


class DebateState(TypedDict):
    topic: str
    pro_arguments: Annotated[List[str], add]
    con_arguments: Annotated[List[str], add]
    rebuttals: Annotated[List[str], add]
    turn: int
    max_turns: int
    winner: Optional[str]


def pro_agent(state: DebateState) -> dict:
    """찬성 측"""
    turn = state["turn"]
    arguments = [
        "찬성 1: 효율성이 크게 향상됩니다.",
        "찬성 2: 비용 절감 효과가 있습니다.",
        "찬성 3: 사용자 만족도가 높아집니다."
    ]
    arg = arguments[min(turn, len(arguments) - 1)]
    return {"pro_arguments": [f"[턴 {turn + 1}] {arg}"]}


def con_agent(state: DebateState) -> dict:
    """반대 측"""
    turn = state["turn"]
    arguments = [
        "반대 1: 초기 투자 비용이 큽니다.",
        "반대 2: 기존 시스템과 호환성 문제가 있습니다.",
        "반대 3: 학습 곡선이 높습니다."
    ]
    arg = arguments[min(turn, len(arguments) - 1)]
    return {"con_arguments": [f"[턴 {turn + 1}] {arg}"]}


def rebuttal_round(state: DebateState) -> dict:
    """반박 라운드"""
    last_pro = state["pro_arguments"][-1] if state["pro_arguments"] else ""
    last_con = state["con_arguments"][-1] if state["con_arguments"] else ""

    rebuttals = []
    if last_con:
        rebuttals.append(f"찬성 반박: {last_con}에 대해 - 장기적 이익이 더 큽니다")
    if last_pro:
        rebuttals.append(f"반대 반박: {last_pro}에 대해 - 정량적 근거가 부족합니다")

    return {"rebuttals": rebuttals, "turn": state["turn"] + 1}


def judge(state: DebateState) -> dict:
    """판정"""
    # 주장 개수만 비교하므로 턴 수가 같으면 무승부 (실제로는 LLM이 논증을 평가)
    pro_count = len(state["pro_arguments"])
    con_count = len(state["con_arguments"])

    if pro_count > con_count:
        winner = "찬성 측 승리"
    elif con_count > pro_count:
        winner = "반대 측 승리"
    else:
        winner = "무승부"

    return {"winner": winner}


def check_continue(state: DebateState):
    if state["turn"] >= state["max_turns"]:
        return "judge"
    return "continue"


graph = StateGraph(DebateState)

graph.add_node("pro", pro_agent)
graph.add_node("con", con_agent)
graph.add_node("rebuttal", rebuttal_round)
graph.add_node("judge", judge)

graph.set_entry_point("pro")
graph.add_edge("pro", "con")
graph.add_edge("con", "rebuttal")

graph.add_conditional_edges(
    "rebuttal",
    check_continue,
    {"continue": "pro", "judge": "judge"}
)

graph.add_edge("judge", END)

app = graph.compile()

result = app.invoke({
    "topic": "AI 도입 여부",
    "pro_arguments": [],
    "con_arguments": [],
    "rebuttals": [],
    "turn": 0,
    "max_turns": 3,
    "winner": None
})

print(f"토론 주제: {result['topic']}")
print("\n찬성 측:")
for arg in result["pro_arguments"]:
    print(f"  {arg}")
print("\n반대 측:")
for arg in result["con_arguments"]:
    print(f"  {arg}")
print(f"\n결과: {result['winner']}")
