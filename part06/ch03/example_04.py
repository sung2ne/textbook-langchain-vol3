from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict
from operator import add


class ExpertPanelState(TypedDict):
    question: str
    expert_opinions: Dict[str, str]
    synthesis: str
    confidence: float


def tech_expert(state: ExpertPanelState) -> dict:
    """기술 전문가"""
    opinions = state["expert_opinions"].copy()
    opinions["기술전문가"] = f"기술적 관점: '{state['question']}'에 대해 - 구현 가능하며 최신 기술 활용 권장"
    return {"expert_opinions": opinions}


def business_expert(state: ExpertPanelState) -> dict:
    """비즈니스 전문가"""
    opinions = state["expert_opinions"].copy()
    opinions["비즈니스전문가"] = f"사업적 관점: '{state['question']}'에 대해 - ROI 분석 필요, 시장 잠재력 높음"
    return {"expert_opinions": opinions}


def ux_expert(state: ExpertPanelState) -> dict:
    """UX 전문가"""
    opinions = state["expert_opinions"].copy()
    opinions["UX전문가"] = f"사용자 관점: '{state['question']}'에 대해 - 사용성 테스트 필수, 직관적 인터페이스 중요"
    return {"expert_opinions": opinions}


def legal_expert(state: ExpertPanelState) -> dict:
    """법률 전문가"""
    opinions = state["expert_opinions"].copy()
    opinions["법률전문가"] = f"법적 관점: '{state['question']}'에 대해 - 개인정보 보호법 준수 필요"
    return {"expert_opinions": opinions}


def synthesize(state: ExpertPanelState) -> dict:
    """의견 종합"""
    opinions = state["expert_opinions"]

    synthesis = "전문가 종합 의견:\n"
    for expert, opinion in opinions.items():
        synthesis += f"- {expert}: {opinion}\n"

    synthesis += "\n결론: 다각도 검토 완료, 조건부 진행 권장"

    # 신뢰도 (전문가 수에 비례)
    confidence = min(len(opinions) / 4, 1.0)

    return {"synthesis": synthesis, "confidence": confidence}


graph = StateGraph(ExpertPanelState)

# 전문가 의견 수렴
graph.add_node("tech", tech_expert)
graph.add_node("business", business_expert)
graph.add_node("ux", ux_expert)
graph.add_node("legal", legal_expert)
graph.add_node("synthesize", synthesize)

graph.set_entry_point("tech")

# 순차적으로 (병렬 시뮬레이션)
graph.add_edge("tech", "business")
graph.add_edge("business", "ux")
graph.add_edge("ux", "legal")
graph.add_edge("legal", "synthesize")

graph.add_edge("synthesize", END)

app = graph.compile()

result = app.invoke({
    "question": "AI 챗봇 서비스를 출시해야 할까요?",
    "expert_opinions": {},
    "synthesis": "",
    "confidence": 0.0
})

print(f"질문: {result['question']}\n")
print(result["synthesis"])
print(f"\n신뢰도: {result['confidence']:.0%}")
