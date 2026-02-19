from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Optional, Literal
from operator import add
from datetime import datetime


class CorporateState(TypedDict):
    # 요청
    request: str
    request_type: str
    priority: str

    # 조직 구조
    current_level: int  # 0: C-level, 1: Director, 2: Manager, 3: Staff
    current_handler: str
    delegation_path: Annotated[List[str], add]

    # 처리 결과
    approvals: Annotated[List[str], add]
    outputs: Annotated[List[str], add]

    # 상태
    status: str
    final_result: str


def classify_request(state: CorporateState) -> dict:
    """요청 분류"""
    request = state["request"].lower()

    if "전략" in request or "비전" in request:
        return {
            "request_type": "strategic",
            "priority": "high",
            "current_handler": "ceo",
            "delegation_path": ["요청 접수"]
        }
    elif "예산" in request or "재무" in request:
        return {
            "request_type": "financial",
            "priority": "high",
            "current_handler": "cfo",
            "delegation_path": ["요청 접수"]
        }
    elif "기술" in request or "개발" in request or "IT" in request:
        return {
            "request_type": "technical",
            "priority": "medium",
            "current_handler": "cto",
            "delegation_path": ["요청 접수"]
        }
    else:
        return {
            "request_type": "operational",
            "priority": "normal",
            "current_handler": "coo",
            "delegation_path": ["요청 접수"]
        }


# C-Level
def ceo_handler(state: CorporateState) -> dict:
    """CEO: 전략적 결정"""
    if state["priority"] == "high":
        return {
            "approvals": ["CEO 승인"],
            "current_handler": "strategy_director",
            "current_level": 1,
            "delegation_path": ["CEO → 전략이사"]
        }
    return {
        "current_handler": "coo",
        "delegation_path": ["CEO → COO 위임"]
    }


def cfo_handler(state: CorporateState) -> dict:
    """CFO: 재무 결정"""
    return {
        "approvals": ["CFO 검토"],
        "current_handler": "finance_director",
        "current_level": 1,
        "delegation_path": ["CFO → 재무이사"]
    }


def cto_handler(state: CorporateState) -> dict:
    """CTO: 기술 결정"""
    return {
        "approvals": ["CTO 검토"],
        "current_handler": "tech_director",
        "current_level": 1,
        "delegation_path": ["CTO → 기술이사"]
    }


def coo_handler(state: CorporateState) -> dict:
    """COO: 운영 결정"""
    return {
        "approvals": ["COO 검토"],
        "current_handler": "ops_director",
        "current_level": 1,
        "delegation_path": ["COO → 운영이사"]
    }


# Director Level
def strategy_director(state: CorporateState) -> dict:
    return {
        "current_handler": "strategy_manager",
        "current_level": 2,
        "delegation_path": ["전략이사 → 전략팀장"]
    }


def finance_director(state: CorporateState) -> dict:
    return {
        "current_handler": "finance_manager",
        "current_level": 2,
        "delegation_path": ["재무이사 → 재무팀장"]
    }


def tech_director(state: CorporateState) -> dict:
    return {
        "current_handler": "dev_manager",
        "current_level": 2,
        "delegation_path": ["기술이사 → 개발팀장"]
    }


def ops_director(state: CorporateState) -> dict:
    return {
        "current_handler": "ops_manager",
        "current_level": 2,
        "delegation_path": ["운영이사 → 운영팀장"]
    }


# Manager Level
def strategy_manager(state: CorporateState) -> dict:
    return {
        "outputs": [f"전략팀: '{state['request']}' 분석 완료"],
        "status": "completed",
        "delegation_path": ["전략팀장 처리"]
    }


def finance_manager(state: CorporateState) -> dict:
    return {
        "outputs": [f"재무팀: '{state['request']}' 검토 완료"],
        "status": "completed",
        "delegation_path": ["재무팀장 처리"]
    }


def dev_manager(state: CorporateState) -> dict:
    return {
        "outputs": [f"개발팀: '{state['request']}' 구현 완료"],
        "status": "completed",
        "delegation_path": ["개발팀장 처리"]
    }


def ops_manager(state: CorporateState) -> dict:
    return {
        "outputs": [f"운영팀: '{state['request']}' 처리 완료"],
        "status": "completed",
        "delegation_path": ["운영팀장 처리"]
    }


def finalize(state: CorporateState) -> dict:
    path = " → ".join(state["delegation_path"])
    return {
        "final_result": f"처리 완료\n경로: {path}\n승인: {', '.join(state['approvals']) or '없음'}"
    }


def route_handler(state: CorporateState) -> str:
    if state["status"] == "completed":
        return "finalize"
    return state["current_handler"]


graph = StateGraph(CorporateState)

# 노드 추가
graph.add_node("classify", classify_request)

# C-Level
graph.add_node("ceo", ceo_handler)
graph.add_node("cfo", cfo_handler)
graph.add_node("cto", cto_handler)
graph.add_node("coo", coo_handler)

# Director Level
graph.add_node("strategy_director", strategy_director)
graph.add_node("finance_director", finance_director)
graph.add_node("tech_director", tech_director)
graph.add_node("ops_director", ops_director)

# Manager Level
graph.add_node("strategy_manager", strategy_manager)
graph.add_node("finance_manager", finance_manager)
graph.add_node("dev_manager", dev_manager)
graph.add_node("ops_manager", ops_manager)

# Finalize
graph.add_node("finalize", finalize)

# 연결
graph.set_entry_point("classify")

# classify → C-Level
graph.add_conditional_edges(
    "classify",
    route_handler,
    {
        "ceo": "ceo",
        "cfo": "cfo",
        "cto": "cto",
        "coo": "coo"
    }
)

# C-Level → Director
for c_level in ["ceo", "cfo", "cto", "coo"]:
    graph.add_conditional_edges(
        c_level,
        route_handler,
        {
            "strategy_director": "strategy_director",
            "finance_director": "finance_director",
            "tech_director": "tech_director",
            "ops_director": "ops_director",
            "coo": "coo"  # CEO가 COO로 위임하는 경우
        }
    )

# Director → Manager
for director in ["strategy_director", "finance_director", "tech_director", "ops_director"]:
    graph.add_conditional_edges(
        director,
        route_handler,
        {
            "strategy_manager": "strategy_manager",
            "finance_manager": "finance_manager",
            "dev_manager": "dev_manager",
            "ops_manager": "ops_manager"
        }
    )

# Manager → Finalize
for manager in ["strategy_manager", "finance_manager", "dev_manager", "ops_manager"]:
    graph.add_conditional_edges(
        manager,
        route_handler,
        {"finalize": "finalize"}
    )

graph.add_edge("finalize", END)

app = graph.compile()

# 테스트
requests = [
    "신규 사업 전략 수립",
    "내년 예산 검토",
    "신규 기능 개발 요청",
    "사무실 이전 계획"
]

for req in requests:
    result = app.invoke({
        "request": req,
        "request_type": "",
        "priority": "",
        "current_level": 0,
        "current_handler": "",
        "delegation_path": [],
        "approvals": [],
        "outputs": [],
        "status": "",
        "final_result": ""
    })

    print(f"=== 요청: {req} ===")
    print(result["final_result"])
    print()
